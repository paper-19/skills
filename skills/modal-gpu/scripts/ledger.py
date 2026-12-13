"""Per-run ledger and price lookup for Modal jobs. Standard library only; no modal import.

Inside a Modal function (copy this file next to your app and add it to the image with
`.add_local_python_source("ledger")`):

    import ledger
    ledger.expect_gpu(["B200", "H200"])           # fail fast; returns the entry that matched
    with ledger.run("eager-b1", gpu=["B200", "H200"], volume=results) as rec:
        with rec.phase("load"):
            model = load_model(...)
        with rec.phase("measure"):
            ...
        rec.note(tokens=128, median_ms=6.1)

Records hold time and hardware, not money: cost is computed later, on your machine, from current
rates (`modal_lookup.py spend ./ledger`). Each run writes its own JSON file (concurrent writers to
one file on a Volume lose data).

On your machine, `rates()` returns Modal's current per-second prices: from `modal billing rates
--json` (cached for a day), or from a rates file you keep (MODAL_GPU_RATES, default
~/.cache/modal-gpu/rates.json). Nothing here hardcodes a price.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import signal
import socket
import subprocess
import sys
import threading
import time
import uuid
import _thread
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

# ---------------------------------------------------------------- GPUs

MODAL_GPUS = ["T4", "L4", "A10", "L40S", "A100", "A100-40GB", "A100-80GB", "RTX-PRO-6000",
              "H100", "H100!", "H200", "B200", "B200+", "B300"]

# Substrings of `nvidia-smi --query-gpu=name` -> Modal type, most specific first.
_SMI_TO_MODAL = [
    ("B300", "B300"), ("B200", "B200"), ("H200", "H200"), ("H100", "H100"),
    ("RTX PRO 6000", "RTX-PRO-6000"), ("A100-SXM4-80GB", "A100-80GB"), ("A100 80GB", "A100-80GB"),
    ("A100-PCIE-80GB", "A100-80GB"), ("A100", "A100-40GB"), ("L40S", "L40S"), ("A10", "A10"),
    ("L4", "L4"), ("T4", "T4"),
]
# What an unpinned request may land on (billed as requested).
_MAY_LAND_ON = {"H100": {"H100", "H200"}, "H100!": {"H100"}, "A100": {"A100-40GB", "A100-80GB"},
                "B200+": {"B200", "B300"}}
# Which rate a requested type is billed at.
BILLED_AS = {"H100!": "H100", "B200+": "B200", "A100": "A100-40GB"}


class WrongGPU(RuntimeError):
    pass


def detect_gpus() -> list[str]:
    """GPU names from nvidia-smi, one per device; [] if none."""
    if not shutil.which("nvidia-smi"):
        return []
    r = subprocess.run(["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"],
                       capture_output=True, text=True)
    return [line.strip() for line in r.stdout.splitlines() if line.strip()]


def modal_type(smi_name: str) -> str | None:
    for needle, t in _SMI_TO_MODAL:
        if needle in smi_name:
            return t
    return None


def _split(spec: str) -> tuple[str, int]:
    if ":" in spec:
        t, c = spec.split(":")
        return t, int(c)
    return spec, 1


def expect_gpu(expected: str | list[str]) -> str:
    """Raise at once unless the container has one of the requested GPU types.

    `expected` is what you passed as `gpu=`: a string ("B200", "H100!", "H100:2") or a fallback
    list (["B200", "H200"]). Unpinned types accept their documented upgrades (H100 -> H200,
    A100 -> 80GB, B200+ -> B300). Returns the entry that matched (the one you're billed for).
    Call it before downloading or loading anything.
    """
    names = detect_gpus()
    got = [modal_type(n) for n in names]
    for entry in [expected] if isinstance(expected, str) else expected:
        t, count = _split(entry)
        allowed = _MAY_LAND_ON.get(t, {t})
        if len(got) >= count and all(g in allowed for g in got[:count]):
            return entry
    raise WrongGPU(f"expected {expected}, got {names or 'no GPU'}")


# ---------------------------------------------------------------- run records

_LAUNCH_PROBE = """
import time, torch
if not torch.cuda.is_available():
    print("nan"); raise SystemExit
x = torch.zeros(1, device="cuda")
for _ in range(2000):
    x.add_(1)
torch.cuda.synchronize()
t = time.perf_counter()
for _ in range(20000):
    x.add_(1)
torch.cuda.synchronize()
print(1e6 * (time.perf_counter() - t) / 20000)
"""


def host_info(launch: bool = True) -> dict:
    """What the host looks like, for comparing runs: CPU count and model (gVisor often hides it), GPU driver,
    a pure-Python timing, and the time of one bare CUDA kernel launch. At batch 1 in eager mode, decode latency
    tracks the last two more than the GPU.

    The launch timing runs in a subprocess (about 5 s, mostly importing torch) so this process doesn't
    initialise CUDA: some frameworks change how they start worker processes when the parent already has. Skipped if
    torch isn't installed."""
    info: dict = {"nproc": os.cpu_count()}
    try:
        with open("/proc/cpuinfo") as f:
            model = next((ln.split(":", 1)[1].strip() for ln in f if ln.startswith("model name")), None)
        if model:
            info["cpu_model"] = model
    except OSError:
        pass
    if shutil.which("nvidia-smi"):
        r = subprocess.run(["nvidia-smi", "--query-gpu=driver_version", "--format=csv,noheader"],
                           capture_output=True, text=True)
        if r.stdout.strip():
            info["driver"] = r.stdout.splitlines()[0].strip()
    t = time.perf_counter()
    n = 0
    for i in range(1_000_000):
        n += i
    info["python_loop_ms"] = round(1000 * (time.perf_counter() - t), 1)  # 1M additions
    if launch and shutil.which("nvidia-smi"):
        try:
            r = subprocess.run([sys.executable, "-c", _LAUNCH_PROBE], capture_output=True, text=True, timeout=120)
            v = float(r.stdout.strip().splitlines()[-1])
            if v == v:  # not NaN
                info["launch_us"] = round(v, 2)
        except (subprocess.TimeoutExpired, ValueError, IndexError):
            pass
    return info


PACKAGES = ("torch", "triton", "jax", "transformers", "modal")  # recorded when installed, plus the job's own


def package_versions(names=PACKAGES) -> dict[str, str]:
    """Installed versions of the packages that change results; missing ones are left out."""
    from importlib import metadata
    out = {}
    for n in names:
        try:
            out[n] = metadata.version(n)
        except metadata.PackageNotFoundError:
            pass
    return out


def provenance(config: dict | None = None, repo: str | None = None) -> dict:
    """What produced a run, captured on your machine (the container has no git): the commit, whether the
    tree had uncommitted changes (and a hash of them, so two dirty runs can be told apart), and the config
    you pass. Pass the result to run(..., provenance=...)."""
    out: dict = {"config": config or {}}

    def git(*args):
        r = subprocess.run(["git", *args], capture_output=True, text=True, cwd=repo)
        return r.stdout.strip() if r.returncode == 0 else None

    if shutil.which("git") and git("rev-parse", "--is-inside-work-tree") == "true":
        out["commit"] = git("rev-parse", "HEAD")
        status = git("status", "--porcelain") or ""
        out["dirty"] = bool(status)
        if status:
            import hashlib
            diff = (git("diff", "HEAD") or "") + status
            out["changes_sha"] = hashlib.sha256(diff.encode()).hexdigest()[:12]
            out["changed_files"] = len(status.splitlines())
    else:
        out["commit"] = None  # not a git repo: results can't be tied to a code version
    return out


# ---------- workspace settings ----------

SETTINGS_FILE = "modal-gpu.json"
_SETTINGS_ENV = {"gpu_limit": ("MODAL_GPU_LIMIT", int), "budget_usd": ("MODAL_GPU_BUDGET_USD", float),
                 "budget_since": ("MODAL_GPU_BUDGET_SINCE", str), "ask_above_usd": ("MODAL_GPU_ASK_ABOVE_USD", float)}


def settings(start: str | None = None) -> dict:
    """The workspace's settings: modal-gpu.json in the working folder or the nearest parent, then
    environment variables (MODAL_GPU_LIMIT, MODAL_GPU_BUDGET_USD, MODAL_GPU_BUDGET_SINCE,
    MODAL_GPU_ASK_ABOVE_USD) on top. Keys: gpu_limit, budget_usd, budget_since (ISO date), ask_above_usd,
    own_gpus ([{"name", "vram_gb", "fp8", "fp4", "access", "notes"}]: GPUs the workspace already has, wherever
    they are; "access" says how to reach one, and none means not reachable yet). `_path` says where they came
    from."""
    out: dict = {}
    d = Path(start or os.getcwd()).resolve()
    for folder in (d, *d.parents):
        f = folder / SETTINGS_FILE
        if f.is_file():
            try:
                out = json.loads(f.read_text())
                out["_path"] = str(f)
            except json.JSONDecodeError as e:
                out = {"_error": f"{f}: {e}"}
            break
    for key, (env, typ) in _SETTINGS_ENV.items():
        if os.environ.get(env):
            out[key] = typ(os.environ[env])
    return out


def spent_since(date: str) -> tuple[float | None, str]:
    """Billed spend since `date` (ISO, inclusive) from `modal billing report`, credits included, or
    (None, reason). Daily `--start` ranges leave out the current day and hourly ones the current hour
    (modal 1.7), so this reads `--for "this month"` and `"last month"` (which include today) and filters by
    date, with a daily `--start` range only for anything older."""
    if not shutil.which("modal"):
        return None, "modal CLI not on PATH"

    def report(*args):
        r = subprocess.run(["modal", "billing", "report", *args, "--json"], capture_output=True, text=True,
                           timeout=120)
        if r.returncode != 0:
            raise RuntimeError((r.stderr or r.stdout).strip()[-200:])
        return json.loads(r.stdout or "[]")

    today = datetime.now(timezone.utc).date()
    month_start = today.replace(day=1)
    from datetime import timedelta
    last_month_start = (month_start - timedelta(days=1)).replace(day=1)
    try:
        rows = report("--for", "this month")
        if date < month_start.isoformat():
            rows += report("--for", "last month")
        if date < last_month_start.isoformat():  # daily reports span at most 31 days
            from datetime import date as _date, timedelta
            start = _date.fromisoformat(date)
            while start < last_month_start:
                end = min(start + timedelta(days=31), last_month_start)
                rows += report("--start", start.isoformat(), "--end", end.isoformat())
                start = end
    except (subprocess.TimeoutExpired, RuntimeError, ValueError) as e:
        return None, f"modal billing report failed: {e}"
    seen, total = set(), 0.0
    for x in rows:
        key = (x.get("interval_start"), x.get("object_id"), x.get("description"), x.get("environment"))
        if key in seen or (x.get("interval_start") or "")[:10] < date:
            continue
        seen.add(key)
        total += float(x.get("cost") or 0)
    return total, "modal billing report"


def check_budget(worst_usd: float | None, confirmed: bool = False, cfg: dict | None = None) -> tuple[bool, str]:
    """Before a run: (go, message). Refuses when the worst case exceeds what's left of the workspace
    budget, or exceeds ask_above_usd without `confirmed`. With no settings, always goes."""
    cfg = settings() if cfg is None else cfg
    if worst_usd is None:
        return True, "worst case unknown (no rate): budget not checked"
    msgs = []
    if cfg.get("budget_usd") is not None:
        since = cfg.get("budget_since") or datetime.now(timezone.utc).strftime("%Y-%m-01")
        spent, src = spent_since(since)
        if spent is None:
            msgs.append(f"budget not checked: {src}")
        else:
            left = cfg["budget_usd"] - spent
            msgs.append(f"budget ${cfg['budget_usd']:.2f} since {since}: ${spent:.2f} spent, ${left:.2f} left")
            if worst_usd > left:
                return False, "; ".join(msgs) + f". Worst case ${worst_usd:.2f} exceeds it: refused " \
                                                "(shorten the timeout, use a cheaper GPU, or raise the budget)"
    ask = cfg.get("ask_above_usd")
    if ask is not None and worst_usd > ask and not confirmed:
        return False, "; ".join(msgs + [f"worst case ${worst_usd:.2f} is above the ${ask:.2f} ask-first "
                                        "threshold: get approval, then rerun with --confirm-spend"])
    return True, "; ".join(msgs) or "no workspace budget set"


def _process_age() -> float | None:
    """Seconds since this process started (Linux /proc), or None."""
    try:
        stat = Path("/proc/self/stat").read_text()
        start_ticks = int(stat.rsplit(")", 1)[1].split()[19])
        uptime = float(Path("/proc/uptime").read_text().split()[0])
        age = uptime - start_ticks / os.sysconf("SC_CLK_TCK")
        return age if 0 <= age < 86400 else None
    except Exception:
        return None


_first_run_in_process = True


def on_modal() -> bool:
    """True inside a Modal container."""
    return bool(os.environ.get("MODAL_TASK_ID") or os.environ.get("MODAL_IS_REMOTE"))


class Hung(RuntimeError):
    """Raised in the main thread when the watchdog finds a stall or an overrun phase."""


class Record:
    def __init__(self, label: str, gpu, cpu: float | None, mem_gib: float | None):
        global _first_run_in_process
        requested = gpu if gpu is None or isinstance(gpu, str) else list(gpu)
        seen = detect_gpus()
        billed = None
        if requested is not None:
            try:
                billed = expect_gpu(requested)
            except WrongGPU:
                billed = requested if isinstance(requested, str) else None
        elif seen:
            billed = modal_type(seen[0]) if on_modal() else seen[0]
        t, count = _split(billed) if billed else (None, len(seen) or 0)
        platform = "modal" if on_modal() else "own"
        self.data: dict = {
            "label": label,
            "id": uuid.uuid4().hex[:8],
            "start": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "status": "running",
            "platform": platform,  # "own": a GPU the workspace already has, not billed per second
            "requested_gpu": requested,
            "billed_gpu": t,
            "gpu_count": count,
            "gpus_seen": seen,
            "cpu": cpu,
            "mem_gib": mem_gib,
            "phases": {},
            "notes": {},
            "hostname": None if platform == "modal" else socket.gethostname(),
            "modal": {k: v for k, v in os.environ.items()
                      if k in ("MODAL_TASK_ID", "MODAL_APP_ID", "MODAL_ENVIRONMENT", "MODAL_REGION",
                               "MODAL_CLOUD_PROVIDER")},
        }
        # Time the process ran before the first ledger run (imports, Python start), counted once
        # per process. The image pull and container scheduling before that are still invisible.
        if _first_run_in_process:
            self.data["before_ledger_s"] = round(_process_age() or 0.0, 2)
            _first_run_in_process = False
        self._t0 = time.monotonic()
        self._lock = threading.Lock()
        self._last_beat = self._t0
        self._phase: tuple[str, float, float | None] | None = None  # name, start, max_s
        self._hung: str | None = None

    @contextmanager
    def phase(self, name: str, max_s: float | None = None):
        """Time a phase. With max_s, the watchdog treats running past it as a hang."""
        t = time.monotonic()
        with self._lock:
            outer, self._phase, self._last_beat = self._phase, (name, t, max_s), t
        try:
            yield
        finally:
            now = time.monotonic()
            with self._lock:
                self.data["phases"][name] = self.data["phases"].get(name, 0.0) + now - t
                self._phase, self._last_beat = outer, now

    def beat(self, **progress):
        """Mark progress (resets the stall timer); keyword values are kept as the last progress note."""
        with self._lock:
            self._last_beat = time.monotonic()
            if progress:
                self.data["last_progress"] = progress

    def note(self, **kv):
        self.data["notes"].update(kv)

    def _check(self, stall_s: float | None) -> str | None:
        now = time.monotonic()
        with self._lock:
            if self._phase and self._phase[2] is not None and now - self._phase[1] > self._phase[2]:
                return f"phase {self._phase[0]!r} ran past max_s={self._phase[2]:g}"
            if stall_s is not None and now - self._last_beat > stall_s:
                where = f" in phase {self._phase[0]!r}" if self._phase else ""
                return f"no progress for {now - self._last_beat:.0f} s{where} (stall_s={stall_s:g})"
        return None


def _write(rec: Record, out_dir: str, volume) -> None:
    d = rec.data
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    safe = re.sub(r"[^A-Za-z0-9_.-]", "_", d["label"])
    stamp = d["start"].replace(":", "").replace("-", "").split("+")[0]
    path = out / f"{stamp}-{safe}-{d['id']}.json"
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(d, indent=1))
    tmp.replace(path)
    if volume is not None:
        try:
            volume.commit()
        except Exception:
            pass  # background commits still persist it


def _current_call_id() -> str | None:
    """The Modal function call running this code; call it from the main thread (it's per-context)."""
    try:
        import modal  # present in every Modal container; this module doesn't need it elsewhere

        return modal.current_function_call_id()
    except Exception:
        return None


def _cancel_modal_call(fc_id: str | None) -> bool:
    """Cancel a Modal function call without a retry, terminating its container.

    In a .map() or .starmap(), the function call is the whole map: every input is cancelled.
    """
    if not fc_id:
        print("[ledger] no Modal function call id (not in a Modal container?)", file=sys.stderr, flush=True)
        return False
    try:
        import modal

        modal.FunctionCall.from_id(fc_id).cancel(terminate_containers=True)
        return True
    except Exception as e:
        print(f"[ledger] couldn't cancel the call: {type(e).__name__}: {e}", file=sys.stderr, flush=True)
        return False


def _finish(rec: Record, status: str, error: str | None) -> None:
    d = rec.data
    d["seconds"] = round(time.monotonic() - rec._t0, 2)
    d["status"] = status
    if error:
        d["error"] = error[:500]
    d["phases"] = {k: round(v, 2) for k, v in d["phases"].items()}


@contextmanager
def run(label: str, *, gpu=None, cpu: float | None = None, mem_gib: float | None = None,
        out_dir: str | None = None, volume=None, stall_s: float | None = None,
        grace_s: float = 30.0, check_every_s: float = 5.0, host: bool = True, provenance: dict | None = None,
        packages: list[str] | tuple = ()):
    """Time a run and record it in out_dir/<start>-<label>-<id>.json (default: /results/ledger on Modal,
    ./ledger anywhere else, so the same code records runs on the workspace's own GPUs).

    The record is written when the run starts ("status": "running") and rewritten when it ends
    ("ok", "error" or "hung"). A run killed from outside (timeout, preemption, `modal app stop`)
    keeps its "running" record, so `spend` can still see it.

    Watchdog: with stall_s, the run is hung if nothing calls rec.beat() or enters/leaves a phase
    for stall_s seconds; a phase with max_s is hung once it runs longer. On a hang the record is
    written as "hung" and Hung is raised in the main thread. If the main thread is stuck in native
    code (a CUDA or NCCL call) and doesn't unwind within grace_s, the watchdog cancels the Modal
    function call (no retry; in a .map() that cancels the whole map) and terminates the container;
    only if that fails does it exit the process, which Modal treats as a crash and retries. Either
    way the GPU stops billing well before the timeout.

    gpu: what you passed as `gpu=` (string or fallback list); default: detected. cpu and
    mem_gib: what you requested, if you want them costed. host: record host_info() (about 5 s, in a
    phase named "host"), so `spend` can flag runs whose hosts differ. provenance: what produced the run,
    from provenance() on your machine (git commit, uncommitted changes, config); package versions and the
    Modal image id are added here. packages: names whose installed versions to record, on top of PACKAGES
    (the template passes the names from GPU_PACKAGES).
    """
    out_dir = out_dir or ("/results/ledger" if on_modal() else "ledger")
    rec = Record(label, gpu, cpu, mem_gib)
    rec.data["provenance"] = {**(provenance or {}), "packages": package_versions((*PACKAGES, *packages)),
                              "image_id": os.environ.get("MODAL_IMAGE_ID")}
    if host:
        t = time.monotonic()
        rec.data["host"] = host_info(launch=bool(rec.data["gpus_seen"]))
        rec.data["phases"]["host"] = time.monotonic() - t
    _write(rec, out_dir, volume)
    fc_id = _current_call_id()  # here, in the main thread: the watchdog thread can't see it
    stop = threading.Event()

    def watchdog():
        while not stop.wait(check_every_s):
            reason = rec._check(stall_s)
            if reason is None:
                continue
            rec._hung = reason
            _finish(rec, "hung", reason)
            _write(rec, out_dir, volume)
            print(f"[ledger] HUNG: {reason}; stopping the run", file=sys.stderr, flush=True)
            # A real SIGINT to the main thread interrupts blocking syscalls (sleep, waits, reads);
            # Python's handler raises KeyboardInterrupt there, turned into Hung below.
            try:
                signal.pthread_kill(threading.main_thread().ident, signal.SIGINT)
            except Exception:
                _thread.interrupt_main()
            if stop.wait(grace_s):
                return
            # The main thread is stuck in native code. Exiting the process would look like a crashed
            # container, and Modal reruns crashed inputs (8 attempts in testing, with no retries=
            # set): eight hangs instead of one. Cancelling the call terminates it without a retry.
            if on_modal():
                print(f"[ledger] main thread didn't unwind in {grace_s:g} s; cancelling the call",
                      file=sys.stderr, flush=True)
            if on_modal() and _cancel_modal_call(fc_id) and stop.wait(60):
                return
            print("[ledger] still running; exiting the process" + (" (Modal may retry the input)" if on_modal() else ""),
                  file=sys.stderr, flush=True)
            os._exit(3)

    # Always watch: any phase can set max_s. The thread only wakes every check_every_s.
    threading.Thread(target=watchdog, name="ledger-watchdog", daemon=True).start()
    status, error = "ok", None
    try:
        yield rec
    except KeyboardInterrupt as e:
        if rec._hung:
            status, error = "hung", rec._hung
            raise Hung(rec._hung) from e
        status, error = "error", "KeyboardInterrupt"
        raise
    except BaseException as e:  # record failures too, then re-raise
        status, error = ("hung", rec._hung) if rec._hung else ("error", f"{type(e).__name__}: {e}")
        raise
    finally:
        stop.set()
        _finish(rec, status, error)
        _write(rec, out_dir, volume)


# ---------------------------------------------------------------- prices (run locally)

RATES_FILE = Path(os.environ.get("MODAL_GPU_RATES", Path.home() / ".cache" / "modal-gpu" / "rates.json"))
LIVE_MAX_AGE_S = 24 * 3600
STALE_AFTER_DAYS = 60


def _norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", s.lower())


_GPU_BY_NORM = {_norm(g): g for g in MODAL_GPUS if not g.endswith(("!", "+")) and g != "A100"}


def _match_resource(text: str) -> str | None:
    n = _norm(text)
    for key in sorted(_GPU_BY_NORM, key=len, reverse=True):  # a10080gb before a100, l40s before l4
        if key in n:
            return _GPU_BY_NORM[key]
    if "a100" in n:
        return "A100-40GB"
    if "rtxpro" in n or "6000" in n:
        return "RTX-PRO-6000"
    if "memory" in n or "ram" in n or "gib" in n:
        return "memory_gib"
    if "cpu" in n or "core" in n:
        return "cpu_core"
    return None


# A per-second rate above these is really per hour (per-second GPU rates are ~1e-4..3e-3,
# CPU core ~1e-5, memory GiB ~2e-6; hourly figures are ~3600x larger).
_HOURLY_ABOVE = {"cpu_core": 1e-3, "memory_gib": 1e-4}
_GPU_HOURLY_ABOVE = 0.05


def _per_second(res: str, v: float, unit_text: str) -> float:
    if re.search(r"hour|/h\b|\bhr\b", unit_text, re.I):
        return v / 3600
    if v > _HOURLY_ABOVE.get(res, _GPU_HOURLY_ABOVE):
        return v / 3600
    return v


# `modal billing rates --json` (modal 1.7, December 2026): a flat object of strings, per hour, e.g.
# {"gpu_hour_cost_b200": "7.49000", "cpu_hour_cost": "0.04730", "mem_gib_hour_cost": "0.00800",
#  "cpu_hour_cost_sandbox": ..., "endpoints_..._mtok_cost": ...}. Key suffix -> Modal gpu= type.
_RATE_KEY_GPU = {"t4": "T4", "l4": "L4", "a10g": "A10", "a10": "A10", "l40s": "L40S", "a100_40gb": "A100-40GB",
                 "a100_80gb": "A100-80GB", "rtx6000": "RTX-PRO-6000", "rtx_pro_6000": "RTX-PRO-6000",
                 "h100": "H100", "h200": "H200", "b200": "B200", "b300": "B300"}


def _parse_known_format(obj) -> dict[str, float]:
    if not isinstance(obj, dict):
        return {}
    found: dict[str, float] = {}
    for k, v in obj.items():
        try:
            per_h = float(v)
        except (TypeError, ValueError):
            continue
        if k.startswith("gpu_hour_cost_"):
            gpu = _RATE_KEY_GPU.get(k.removeprefix("gpu_hour_cost_"))
            if gpu:
                found[gpu] = per_h / 3600
        elif k == "cpu_hour_cost":  # per physical core (2 vCPU), Function containers
            found["cpu_core"] = per_h / 3600
        elif k == "mem_gib_hour_cost":
            found["memory_gib"] = per_h / 3600
    return found


def parse_rates(obj) -> dict[str, float]:
    """Per-second rates from `modal billing rates --json`.

    Reads the known flat format first; if that finds nothing (the format changed), falls back to
    looking for objects pairing a resource name (a GPU type, CPU, memory) with a number,
    converting per-hour figures (by key or unit name, or by implausible magnitude) to
    per-second. Check the result with `modal_lookup.py prices --show-raw`.
    """
    known = _parse_known_format(obj)
    if known:
        return known
    found: dict[str, float] = {}

    def visit(node, key_hint: str = ""):
        if isinstance(node, dict):
            names = [str(v) for k, v in node.items() if isinstance(v, str)] + [key_hint]
            nums = {k: v for k, v in node.items() if isinstance(v, (int, float)) and not isinstance(v, bool)}
            res = next((r for r in map(_match_resource, names) if r), None)
            if res and nums:
                k, v = next(((k, v) for k, v in nums.items() if re.search(r"rate|price|cost|usd|amount", k, re.I)),
                            next(iter(nums.items())))
                unit = " ".join(str(x) for x in node.values() if isinstance(x, str)) + " " + k
                found.setdefault(res, _per_second(res, float(v), unit))
            for k, v in node.items():
                visit(v, k)
        elif isinstance(node, list):
            for v in node:
                visit(v, key_hint)
        elif isinstance(node, (int, float)) and key_hint:
            res = _match_resource(key_hint)
            if res:
                found.setdefault(res, _per_second(res, float(node), key_hint))

    visit(obj)
    return found


def _read_file() -> dict | None:
    try:
        return json.loads(RATES_FILE.read_text())
    except Exception:
        return None


def _write_file(data: dict) -> None:
    RATES_FILE.parent.mkdir(parents=True, exist_ok=True)
    RATES_FILE.write_text(json.dumps(data, indent=1))


_FAIL_FILE = RATES_FILE.with_suffix(".live-failed")


def fetch_live() -> tuple[dict[str, float] | None, str]:
    """Run `modal billing rates --json`; returns (rates, message). Failures are remembered."""
    rates_, msg = _fetch_live()
    if rates_ is None:
        RATES_FILE.parent.mkdir(parents=True, exist_ok=True)
        _FAIL_FILE.write_text(json.dumps({"at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "msg": msg}))
    elif _FAIL_FILE.exists():
        _FAIL_FILE.unlink()
    return rates_, msg


def _fetch_live() -> tuple[dict[str, float] | None, str]:
    if not shutil.which("modal"):
        return None, "modal CLI not on PATH"
    try:
        r = subprocess.run(["modal", "billing", "rates", "--json"], capture_output=True, text=True, timeout=60)
    except subprocess.TimeoutExpired:
        return None, "modal billing rates timed out"
    if r.returncode != 0:
        return None, f"modal billing rates failed: {(r.stderr or r.stdout).strip()[:200]}"
    try:
        raw = json.loads(r.stdout)
    except json.JSONDecodeError:
        return None, "modal billing rates --json didn't return JSON"
    rates = parse_rates(raw)
    if not rates:
        return None, "couldn't find rates in modal billing rates --json output (format changed?); set them by hand"
    _write_file({"source": "modal billing rates --json", "as_of": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                 "per_second": rates, "raw": raw})
    return rates, "live"


def rates(refresh: bool = False) -> tuple[dict[str, float], dict]:
    """Current per-second rates and their provenance {source, as_of, age_days, warning}.

    Order: the cached live lookup if under a day old; a fresh `modal billing rates --json`;
    the rates file (live cache or hand-entered); otherwise empty (prices unknown).
    """
    data = _read_file()
    fresh_live = (data and data.get("source", "").startswith("modal billing")
                  and _age_s(data.get("as_of")) < LIVE_MAX_AGE_S)
    msg = ""
    recent_fail = None
    try:
        recent_fail = json.loads(_FAIL_FILE.read_text())
        if _age_s(recent_fail.get("at")) > LIVE_MAX_AGE_S:
            recent_fail = None
    except Exception:
        pass
    if refresh or (not fresh_live and not recent_fail):
        live, msg = fetch_live()
        if live:
            data, recent_fail, fresh_live = _read_file(), None, True
    if not data or not data.get("per_second"):
        why = msg or (recent_fail or {}).get("msg") or "no rates file"
        return {}, {"source": None, "warning": f"prices unknown: {why}. "
                    f"Run `modal_lookup.py prices --set B200=<$/s> ...` with figures from modal.com/pricing"}
    age = _age_s(data.get("as_of")) / 86400
    info = {"source": data.get("source"), "as_of": data.get("as_of"), "age_days": round(age, 1)}
    if msg and msg != "live":
        info["live_error"] = msg
    elif recent_fail and not fresh_live:
        info["live_error"] = f"{recent_fail.get('msg')} (at {recent_fail.get('at')}; retried daily or with --refresh)"
    if age > STALE_AFTER_DAYS:
        info["warning"] = (f"rates are {age:.0f} days old ({data.get('source')}): check modal.com/pricing and "
                           f"refresh (`modal_lookup.py prices --refresh` or `--set`)")
    return {k: float(v) for k, v in data["per_second"].items()}, info


def set_rates(pairs: dict[str, float], source: str = "hand-entered from modal.com/pricing") -> None:
    data = _read_file() or {}
    per_s = dict(data.get("per_second", {})) if data.get("source") == source else {}
    per_s.update(pairs)
    _write_file({"source": source, "as_of": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                 "per_second": per_s})


def _age_s(iso: str | None) -> float:
    try:
        return (datetime.now(timezone.utc) - datetime.fromisoformat(iso)).total_seconds()
    except Exception:
        return float("inf")


def gpu_rate(r: dict[str, float], gpu: str | None) -> float | None:
    if not gpu:
        return 0.0
    return r.get(BILLED_AS.get(gpu, gpu))


def estimate(r: dict[str, float], seconds: float, gpu: str | None, gpu_count: int = 1,
             cpu: float | None = None, mem_gib: float | None = None, region_mult: float = 1.0) -> float | None:
    """Cost in $ from rates `r`, or None if a needed rate is missing."""
    g = gpu_rate(r, gpu)
    if g is None:
        return None
    total = g * gpu_count
    if cpu:
        if "cpu_core" not in r:
            return None
        total += cpu * r["cpu_core"]
    if mem_gib:
        if "memory_gib" not in r:
            return None
        total += mem_gib * r["memory_gib"]
    return total * seconds * region_mult
