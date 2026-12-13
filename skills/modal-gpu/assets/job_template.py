"""Template: a cost-aware GPU job on Modal, for any framework.

Copy this file and ../scripts/ledger.py into your project. Edit the CONFIG block and the three hooks
(setup, run_case, teardown); the example hooks time PyTorch matmuls, so the template runs as-is.
For an inference engine or a model, setup() builds it, run_case() runs one unit of work and waits
for it, teardown() frees it. Then:

    modal run job.py                                   # smoke: debug GPU, SMOKE_SWEEP, short timeout
    modal run job.py --mode target-smoke               # each setup once, on the pinned GPU
    modal run --detach job.py --mode measure --label <what-changed>
    modal run job.py --mode measure --sweep sweep.json --model <hf-repo>
    modal run job.py --mode compare --gpus L40S,H100!,B200   # throughput per GPU, for cost per unit:
        then: modal_lookup.py value ./ledger --label compare-<label> --work <units you'll run>

On a GPU the workspace already has (own_gpus in modal-gpu.json), no Modal account or GPU time is needed: the same
hooks and sweep run in-process, recorded to ./ledger and ./results (the `modal` package must be installed, for the
definitions below):

    python job.py                      # SMOKE_SWEEP
    python job.py measure [sweep.json] [label]
    ... --confirm-spend    # when the worst case is above the workspace's ask-first threshold

What it does about cost (references/cost.md):
  1. Weights (if --model is given) download in a CPU-only function, on a small image, into a Volume;
     GPU functions never download. Build-time steps (GPU_BUILD_COMMANDS) and cache Volumes
     (CACHE_VOLUMES) keep cacheable startup work off the GPU's clock.
  2. One container per sweep: each setup runs once, every case runs on it.
  3. Smoke runs go to the cheapest GPU with the same precision. It may take other kernels than the
     pinned GPU, so target-smoke runs every setup of the sweep on the pinned GPU with one case and a
     few iterations before the long run.
  4. Every run writes a ledger record (time per phase, GPU and host seen) to the results Volume; cost
     is computed later at current rates: `modal volume get --force results ledger .`, then
     `modal_lookup.py spend ./ledger --phases`.
  5. The GPU is checked before anything loads; smoke runs have a short timeout; a watchdog stops a
     phase that runs past its limit and records the run as "hung".
  6. The worst case (the timeout, at current rates) is checked against the workspace budget
     (modal-gpu.json) before any GPU starts: over what's left, refused; over the ask-first
     threshold, it needs --confirm-spend.
  7. Each ledger record carries provenance: git commit, uncommitted changes, config, package versions.
  8. run_case reports units of work (UNIT), so the ledger records throughput and `value` can rank GPUs
     by cost per unit, startup included, instead of by price per hour.
"""

import json
import re
import time

import modal

import ledger  # scripts/ledger.py, copied next to this file

# ---------------------------------------------------------------- CONFIG
APP_NAME = "gpu-job"
DEFAULT_MODEL = ""  # Hugging Face repo to cache on the weights Volume, or "" for none; or pass --model
DEFAULT_REVISION = "main"  # pin a commit hash for results you'll compare later
MEASURE_GPU = "B200"  # pinned type for numbers you'll report (modal_lookup.py pick)
DEBUG_GPU = "RTX-PRO-6000"  # cheapest card with the same precision (a list works too); may use other kernels
MEASURE_TIMEOUT_MIN = 60
SMOKE_TIMEOUT_MIN = 15
TARGET_SMOKE_TIMEOUT_MIN = 20
# Price-performance: what one unit of work is (run_case returns how many it did), the GPUs `--mode compare` tries
# by default (pick fits memory and precision first), and the timeout per GPU there.
UNIT = "TFLOP"
COMPARE_GPUS = ["L40S", "H100!", "B200"]
COMPARE_TIMEOUT_MIN = 20
# Watchdog (ledger.run): a phase running past its limit counts as hung; the run stops and is recorded as "hung"
# instead of billing until the timeout. Setup includes first-run JIT and compile work: be generous, then tighten
# from the ledger's phase times.
SETUP_MAX_S = 20 * 60
CASE_MAX_S = 5 * 60  # warm-up or measurement of one case: must cover the slowest setup
HF_HUB = "huggingface_hub==2.7.0"
GPU_PACKAGES = ["torch==2.14.0"]  # everything the hooks import, pinned
# Build-time steps that move work off the GPU's clock, e.g. downloading precompiled kernels. If a step needs to
# see a GPU, set BUILD_GPU to the cheapest type (the layer is cached, so it's paid once). Empty: no build step.
GPU_BUILD_COMMANDS: list[str] = []
BUILD_GPU = None
# Cache directories to keep across containers, path -> Volume name (e.g. a compile or autotune cache).
# Check they fill (`modal volume ls <name>`): not every framework writes where you expect. Never mount one on a
# path the image already fills: Modal refuses to start.
CACHE_VOLUMES: dict[str, str] = {}
BASE_IMAGE = "debian_slim"  # pip CUDA wheels need only the host driver; use a tagged nvidia/cuda:*-devel image
                            # name instead if something compiles with nvcc

# The sweep: setups (each built once per container) x cases (run on it).
DEFAULT_SWEEP = [
    {"setup": {"dtype": "bfloat16"}, "cases": [{"m": 4096, "n": 4096, "k": 4096}, {"m": 8192, "n": 8192, "k": 8192}]},
    {"setup": {"dtype": "float32"}, "cases": [{"m": 4096, "n": 4096, "k": 4096}]},
]
SMOKE_SWEEP = [{"setup": {"dtype": "bfloat16"}, "cases": [{"m": 1024, "n": 1024, "k": 1024, "warmup": 1, "iters": 3}]}]


def target_smoke_sweep(sweep: list[dict]) -> list[dict]:
    """Every setup of `sweep`, unchanged (so the same kernels get built), with only its first case, 1 warm-up and
    3 timed runs."""
    return [{"setup": g["setup"], "cases": [{**g["cases"][0], "warmup": 1, "iters": 3}]} for g in sweep]


# ---------------------------------------------------------------- hooks: replace these
def setup(config: dict, model_path: str | None):
    """Build the expensive state once per setup: load a model, start an engine, compile kernels. Runs in the
    "setup" phase (watchdog: SETUP_MAX_S)."""
    import torch
    return {"dtype": getattr(torch, config["dtype"])}


def run_case(state, case: dict) -> dict:
    """One unit of measured work. Must block until the GPU has finished (synchronize, or wait for the result),
    or the timing measures launch, not work. Returns extra fields for the result row; include "units", the
    units of work (UNIT) this call did, for throughput and cost per unit."""
    import torch
    key = (case["m"], case["n"], case["k"])
    if state.get("key") != key:  # allocate once per case, outside the timed work
        state["a"] = torch.randn(case["m"], case["k"], device="cuda", dtype=state["dtype"])
        state["b"] = torch.randn(case["k"], case["n"], device="cuda", dtype=state["dtype"])
        state["key"] = key
    torch.matmul(state["a"], state["b"])
    torch.cuda.synchronize()
    return {"units": 2 * case["m"] * case["n"] * case["k"] / 1e12}  # TFLOP


def teardown(state) -> None:
    """Free GPU memory before the next setup. If a framework doesn't free it in-process, run one setup per call
    (`.map` over the setups) instead."""
    import gc

    import torch
    state.clear()
    gc.collect()
    torch.cuda.empty_cache()
# ----------------------------------------------------------------

app = modal.App(APP_NAME)
hf_cache = modal.Volume.from_name("hf-cache", create_if_missing=True, version=2)
results = modal.Volume.from_name("results", create_if_missing=True, version=2)
cache_vols = {path: modal.Volume.from_name(name, create_if_missing=True, version=2)
              for path, name in CACHE_VOLUMES.items()}
HF_HOME = "/root/.cache/huggingface"
VOLUMES = {HF_HOME: hf_cache, "/results": results, **cache_vols}
SECRETS = [modal.Secret.from_name("huggingface-secret")]  # HF_TOKEN, for gated models
PACKAGE_NAMES = [re.split(r"[=<>!~\[ ]", p, maxsplit=1)[0] for p in GPU_PACKAGES]  # versions go in the ledger

# Small image for the CPU download step: starts fast, no CUDA stack.
download_image = (
    modal.Image.debian_slim(python_version="3.12")
    .uv_pip_install(HF_HUB)
    .env({"HF_HOME": HF_HOME, "HF_XET_HIGH_PERFORMANCE": "1"})
    .add_local_python_source("ledger")
)
gpu_image = (modal.Image.debian_slim(python_version="3.12") if BASE_IMAGE == "debian_slim"
             else modal.Image.from_registry(BASE_IMAGE, add_python="3.12").entrypoint([]))
gpu_image = gpu_image.uv_pip_install(*GPU_PACKAGES)
if GPU_BUILD_COMMANDS:
    gpu_image = gpu_image.run_commands(*GPU_BUILD_COMMANDS, gpu=BUILD_GPU)
gpu_image = (
    gpu_image
    .env({"HF_HOME": HF_HOME, "HF_HUB_OFFLINE": "1"})  # offline: fail instead of downloading on the GPU
    .add_local_python_source("ledger")  # last: local files are added at start, not built
)


@app.function(image=download_image, cpu=4.0, memory=8192, timeout=60 * 60,
              volumes={HF_HOME: hf_cache, "/results": results}, secrets=SECRETS)
def download(model: str, revision: str) -> str:
    """CPU only: fill the weight cache. Cheap to rerun; skips files already present."""
    from huggingface_hub import snapshot_download

    with ledger.run(f"download:{model}", cpu=4.0, mem_gib=8, volume=results) as rec:
        with rec.phase("download"):
            path = snapshot_download(model, revision=revision)
        hf_cache.commit()
    return path


def _sweep(sweep: list[dict], model_path: str | None, rec) -> list[dict]:
    import statistics

    rows = []
    for group in sweep:
        with rec.phase("setup", max_s=SETUP_MAX_S):
            state = setup(group["setup"], model_path)
        for case in group["cases"]:
            with rec.phase("warmup", max_s=CASE_MAX_S):
                for _ in range(case.get("warmup", 3)):
                    run_case(state, case)
            times, extra = [], {}
            with rec.phase("measure", max_s=CASE_MAX_S):
                for i in range(case.get("iters", 20)):
                    t = time.perf_counter()
                    extra = run_case(state, case) or {}
                    times.append(time.perf_counter() - t)
                    rec.beat(case=case, iteration=i)
            med = statistics.median(times)
            row = {"setup": group["setup"], "case": {k: v for k, v in case.items() if k not in ("warmup", "iters")},
                   **case, "median_s": med,
                   "p90_s": statistics.quantiles(times, n=10)[-1] if len(times) >= 2 else med, **extra}
            if extra.get("units"):
                row["units_per_s"] = extra["units"] / med
            rows.append(row)
            print(json.dumps(row))
        with rec.phase("teardown", max_s=CASE_MAX_S):
            teardown(state)
    return rows


def _run(model_path: str | None, sweep: list[dict], label: str, gpu, prov: dict) -> dict:
    out = {"label": label, "packages": GPU_PACKAGES}
    with ledger.run(label, gpu=gpu, volume=results, provenance=prov, packages=PACKAGE_NAMES) as rec:
        out["gpu"] = rec.data["gpus_seen"]
        out["results"] = _sweep(sweep, model_path, rec)
        rec.note(rows=len(out["results"]), unit=UNIT,
                 throughput=[{"setup": r["setup"], "case": r["case"], "units_per_s": r["units_per_s"]}
                             for r in out["results"] if "units_per_s" in r])
        with open(f"/results/{label}-{time.strftime('%Y%m%d-%H%M%S')}.json", "w") as f:
            json.dump(out, f, indent=1)
    for vol in cache_vols.values():
        vol.commit()
    return out


@app.function(image=gpu_image, gpu=DEBUG_GPU, timeout=SMOKE_TIMEOUT_MIN * 60, volumes=VOLUMES, secrets=SECRETS)
def smoke(model_path: str | None, label: str, prov: dict) -> dict:
    ledger.expect_gpu(DEBUG_GPU)  # fail in seconds, not at the timeout
    return _run(model_path, SMOKE_SWEEP, f"smoke-{label}", DEBUG_GPU, prov)


@app.function(image=gpu_image, gpu=MEASURE_GPU, timeout=TARGET_SMOKE_TIMEOUT_MIN * 60,
              startup_timeout=20 * 60, volumes=VOLUMES, secrets=SECRETS)
def target_smoke(model_path: str | None, sweep: list[dict], label: str, prov: dict) -> dict:
    ledger.expect_gpu(MEASURE_GPU)
    return _run(model_path, target_smoke_sweep(sweep), f"target-smoke-{label}", MEASURE_GPU, prov)


@app.function(image=gpu_image, gpu=MEASURE_GPU, timeout=MEASURE_TIMEOUT_MIN * 60,
              startup_timeout=20 * 60, volumes=VOLUMES, secrets=SECRETS)
def measure(model_path: str | None, sweep: list[dict], label: str, prov: dict) -> dict:
    ledger.expect_gpu(MEASURE_GPU)
    return _run(model_path, sweep, label, MEASURE_GPU, prov)


@app.function(image=gpu_image, gpu=MEASURE_GPU, timeout=COMPARE_TIMEOUT_MIN * 60, startup_timeout=20 * 60,
              volumes=VOLUMES, secrets=SECRETS, max_containers=1, scaledown_window=2)
def compare_on(gpu: str, model_path: str | None, sweep: list[dict], label: str, prov: dict) -> dict:
    """One candidate GPU of --mode compare (called with .with_options(gpu=gpu); one container per GPU)."""
    ledger.expect_gpu(gpu)
    return _run(model_path, sweep, f"compare-{label}", gpu, prov)


def _compare(gpus: list[str], model_path: str | None, plan: list[dict], label: str, prov: dict) -> None:
    limit = int(ledger.settings().get("gpu_limit") or 10)
    wave = max(1, limit - 1)  # leave a slot free for other jobs
    for i in range(0, len(gpus), wave):
        calls = [(g, compare_on.with_options(gpu=g).spawn(g, model_path, plan, label, prov)) for g in gpus[i:i + wave]]
        for g, c in calls:
            try:
                out = c.get()
                for row in out["results"]:
                    print(g, row["setup"], row["case"], f"{row.get('units_per_s', 0):.4g} {UNIT}/s")
            except Exception as e:  # one GPU failing (capacity, OOM) shouldn't lose the others
                print(f"{g}: failed: {e!r}"[:300])
    print(f"value: modal volume get --force results ledger . && python3 <skill-dir>/scripts/modal_lookup.py value "
          f"./ledger --label compare-{label} --work <units of {UNIT} you'll run>")


def run_here(mode: str = "smoke", sweep_file: str = "", label: str = "run") -> None:
    """Run the sweep on this machine's GPU, off Modal: same hooks, ledger and provenance, no image or Volumes.
    Weights come from wherever setup() loads them (HF_HOME here)."""
    import os

    plan = SMOKE_SWEEP if mode == "smoke" else json.load(open(sweep_file)) if sweep_file else DEFAULT_SWEEP
    prov = ledger.provenance({"mode": mode, "sweep": plan, "packages": GPU_PACKAGES, "where": "own"})
    name = f"{'smoke-' if mode == 'smoke' else ''}{label}"
    with ledger.run(name, provenance=prov, packages=PACKAGE_NAMES) as rec:  # writes ./ledger off Modal
        print("GPU:", rec.data["gpus_seen"] or "none found")
        rows = _sweep(plan, None, rec)
        rec.note(rows=len(rows), unit=UNIT,
                 throughput=[{"setup": r["setup"], "case": r["case"], "units_per_s": r["units_per_s"]}
                             for r in rows if "units_per_s" in r])
    os.makedirs("results", exist_ok=True)
    with open(f"results/{name}-{time.strftime('%Y%m%d-%H%M%S')}.json", "w") as f:
        json.dump({"label": name, "gpu": rec.data["gpus_seen"], "results": rows}, f, indent=1)


if __name__ == "__main__":  # python job.py [smoke|measure] [sweep.json] [label]
    import sys

    a = sys.argv[1:]
    run_here(a[0] if a else "smoke", a[1] if len(a) > 1 else "", a[2] if len(a) > 2 else "run")


@app.local_entrypoint()
def main(model: str = DEFAULT_MODEL, revision: str = DEFAULT_REVISION, mode: str = "smoke",
         label: str = "run", sweep: str = "", confirm_spend: bool = False, gpus: str = ""):
    if mode not in ("smoke", "target-smoke", "measure", "compare"):
        raise SystemExit(f"--mode must be smoke, target-smoke, measure or compare, not {mode!r}")
    candidates = [g.strip() for g in gpus.split(",") if g.strip()] or COMPARE_GPUS
    gpu, minutes = {"smoke": (DEBUG_GPU, SMOKE_TIMEOUT_MIN),
                    "target-smoke": (MEASURE_GPU, TARGET_SMOKE_TIMEOUT_MIN),
                    "measure": (MEASURE_GPU, MEASURE_TIMEOUT_MIN),
                    "compare": (candidates, COMPARE_TIMEOUT_MIN)}[mode]
    rates, info = ledger.rates()
    billed = candidates if mode == "compare" else [gpu if isinstance(gpu, str) else gpu[0]]
    costs = [ledger.estimate(rates, minutes * 60, *ledger._split(g)) for g in billed]
    worst = None if any(c is None for c in costs) else sum(costs)  # compare: every candidate to its timeout
    if worst is None:
        print(f"{mode} on {gpu}: worst case unknown ({info.get('warning', 'no rate for one of ' + str(billed))})")
    else:
        print(f"{mode} on {gpu}: worst case ${worst:.2f} "
              f"(timeout {minutes} min{' each' if mode == 'compare' else ''}; rates {info.get('age_days')} days old)")
    # Workspace budget (modal-gpu.json): refuse before any GPU starts.
    go, why = ledger.check_budget(worst, confirmed=confirm_spend)
    print(why)
    if not go:
        raise SystemExit(1)
    if mode == "smoke":
        plan = SMOKE_SWEEP  # smoke ignores --sweep
    elif sweep:
        with open(sweep) as f:
            plan = json.load(f)
    else:
        plan = DEFAULT_SWEEP
    # What produced this run, captured here (the container has no git).
    prov = ledger.provenance({"model": model, "revision": revision, "mode": mode, "gpu": gpu, "sweep": plan,
                              "packages": GPU_PACKAGES, "base_image": BASE_IMAGE,
                              "build_commands": GPU_BUILD_COMMANDS})
    if prov.get("dirty"):
        print(f"note: {prov['changed_files']} uncommitted change(s); recorded as changes {prov['changes_sha']}")
    model_path = None
    if model:
        model_path = download.remote(model, revision)  # CPU; near-instant once cached
        print("weights:", model_path)
    if mode == "compare":
        _compare(candidates, model_path, plan, label, prov)
        return
    if mode == "smoke":
        out = smoke.remote(model_path, label, prov)
    else:
        fn = target_smoke if mode == "target-smoke" else measure
        out = fn.remote(model_path, plan, label, prov)
    for row in out["results"]:
        print(row)
    print("ledger: modal volume get --force results ledger . && "
          "python3 <skill-dir>/scripts/modal_lookup.py spend ./ledger --phases")
