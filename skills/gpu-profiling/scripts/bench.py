#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["torch", "nvidia-ml-py"]
# ///
"""Time a GPU callable with CUDA events, after a timed warmup, while sampling clocks, power and temperature.
Given two targets, compare them in one process, interleaved.

    bench.py MODULE.py:SETUP [B_MODULE.py:SETUP] [--warmup-s 2] [--iters 200] [--min-time-s 1] [--blocks 20]
             [--cold] [--graph] [--pad] [--rtol R --atol A] [--allow-mismatch] [--device 0] [--out times.csv]
             [--json]
    bench.py --compare-runs A.json B.json

SETUP is a function in MODULE.py that takes no arguments, allocates its inputs once, and returns a
zero-argument callable that launches the work to time. MODULE.py can import modules from its own folder. Example:

    def setup():
        import torch
        a = torch.randn(4096, 4096, device="cuda", dtype=torch.bfloat16)
        b = torch.randn(4096, 4096, device="cuda", dtype=torch.bfloat16)
        return lambda: a @ b

Each iteration is bracketed by its own pair of CUDA events; the host synchronises once per block, so the
timed region is the GPU time from the callable's first kernel to its last, including any gaps between its
kernels while the host was still launching them. bench.py also records how long the host takes per call and
notes when that is close to the GPU time (likely launch-bound: compare with --graph). --cold zeroes a buffer
twice the size of L2 before each iteration (outside the timed region). --graph captures the callable in a CUDA
graph and times replays, which removes launch overhead. Per-iteration times go to --out as CSV.

--pad puts a GPU sleep before each iteration so the host can queue the whole callable first: the events then
measure GPU execution without launch gaps (energy and wall time then include the sleeps).

Two targets (A and B): the random seed is reset before each setup, so setups that draw random inputs the same
way get the same inputs. After a shared warmup that alternates A and B, each callable is run once and the
outputs compared with torch.testing.assert_close (dtype-based tolerances, or --rtol/--atol); return the result
from the callable to have it checked. If they differ, bench.py stops (exit 2) unless --allow-mismatch. Timing
alternates blocks in ABBA order (--blocks pairs, default 20), so drift in clocks or temperature falls on both
arms. The report gives each arm's median and clocks, the median B/A ratio over block pairs with a 95% bootstrap
interval, and a verdict: faster or slower only when the interval excludes 1.

--compare-runs A.json B.json checks two single-target --json results from separate runs (GPU model and UUID,
versions, mode, clocks, time apart) and exits 1 if they can't be compared as a code change; no GPU needed.

The events are recorded on the current stream, so work the callable launches on other streams is timed only if
the callable makes the current stream wait for it (torch.cuda.current_stream().wait_stream(s)). bench.py checks
for work still running after the current stream finishes and warns if it finds any.

Energy comes from NVML's whole-GPU energy counter, read before and after the timed loop. It updates about every
100 ms, so it is only meaningful for timing windows of a second or more (the --min-time-s default). With two
targets the blocks are too short to split energy between them, so none is reported.

No profiler should be attached while this runs.
"""

from __future__ import annotations

import argparse
import csv
import importlib.util
import json
import math
import os
import shlex
import sys
import threading
import time

SETTLE = 0.02            # clocks settled if the measured-window SM clock range is within 2% of its median
SAMPLE_S = 0.02          # clock sampling interval
LIMIT_BITS = 0x4 | 0x8 | 0x20 | 0x40 | 0x80   # power cap, HW slowdown, thermal and power-brake reasons


def load(spec: str, tag: str):
    path, _, name = spec.rpartition(":")
    if not path or not name:
        sys.exit("give MODULE.py:SETUP")
    s = importlib.util.spec_from_file_location(f"bench_target_{tag}", path)
    if s is None or s.loader is None:
        sys.exit(f"can't load {path}")
    folder = os.path.dirname(os.path.abspath(path))
    if folder not in sys.path:
        sys.path.insert(0, folder)   # the target can import modules that sit next to it
    mod = importlib.util.module_from_spec(s)
    s.loader.exec_module(mod)
    fn = getattr(mod, name, None)
    if fn is None:
        sys.exit(f"{path} has no {name}")
    return fn


class Sampler(threading.Thread):
    """Samples SM clock, power and temperature through NVML while the benchmark runs."""

    def __init__(self, index: int):
        super().__init__(daemon=True)
        self.rows: list[tuple[float, int, float, int, int]] = []
        self.stop_flag = threading.Event()
        self.ok = False
        try:
            import pynvml
            pynvml.nvmlInit()
            self.nv = pynvml
            self.h = pynvml.nvmlDeviceGetHandleByIndex(index)
            self.ok = True
        except Exception as e:  # NVML missing or no permission: time anyway, report no clocks
            self.err = str(e)

    def run(self):
        if not self.ok:
            return
        nv, h = self.nv, self.h
        while not self.stop_flag.is_set():
            try:
                sm = nv.nvmlDeviceGetClockInfo(h, nv.NVML_CLOCK_SM)
                pw = nv.nvmlDeviceGetPowerUsage(h) / 1000.0
                tp = nv.nvmlDeviceGetTemperature(h, nv.NVML_TEMPERATURE_GPU)
                try:
                    rs = nv.nvmlDeviceGetCurrentClocksEventReasons(h)
                except Exception:
                    rs = nv.nvmlDeviceGetCurrentClocksThrottleReasons(h)
                self.rows.append((time.perf_counter(), sm, pw, tp, rs))
            except Exception:
                pass
            time.sleep(SAMPLE_S)

    def window(self, t0: float, t1: float):
        return [r for r in self.rows if t0 <= r[0] <= t1]

    def energy_mj(self) -> int | None:
        """Whole-GPU energy counter in millijoules (Volta and later), or None if unavailable."""
        if not self.ok:
            return None
        try:
            return int(self.nv.nvmlDeviceGetTotalEnergyConsumption(self.h))
        except Exception:
            return None

    def other_processes(self) -> int:
        if not self.ok:
            return -1
        try:
            procs = self.nv.nvmlDeviceGetComputeRunningProcesses(self.h)
            others = sum(1 for p in procs if p.pid != os.getpid())
            # In a container NVML reports host PIDs, so this process appears under a different PID: if our own
            # PID isn't listed, one of the entries is us.
            if procs and others == len(procs):
                others -= 1
            return others
        except Exception:
            return -1


def pct(xs: list[float], q: float) -> float:
    s = sorted(xs)
    k = (len(s) - 1) * q
    lo, hi = math.floor(k), math.ceil(k)
    return s[lo] + (s[hi] - s[lo]) * (k - lo)


def side_stream_lag_ms(torch, call, n: int = 5) -> tuple[float, float]:
    """Median time the device stays busy after the current stream's end event, and median event time (ms).

    A lag well above the cost of a device synchronisation means the callable leaves work running on other
    streams, which the per-iteration events don't include."""
    lags, evt = [], []
    for _ in range(n):
        torch.cuda.synchronize()
        s, e = torch.cuda.Event(enable_timing=True), torch.cuda.Event(enable_timing=True)
        s.record()
        call()
        e.record()
        e.synchronize()
        ta = time.perf_counter()
        torch.cuda.synchronize()
        lags.append((time.perf_counter() - ta) * 1000)
        evt.append(s.elapsed_time(e))
    return pct(lags, .5), pct(evt, .5)


def prepare(torch, dev, spec: str, tag: str, graph: bool) -> dict:
    """Run SETUP (seeded, measuring what it allocates) and optionally capture the callable in a CUDA graph."""
    torch.manual_seed(0)
    mem0 = torch.cuda.memory_allocated(dev)
    fn = load(spec, tag)()
    setup_bytes = torch.cuda.memory_allocated(dev) - mem0
    if not callable(fn):
        sys.exit(f"{spec}: SETUP must return a zero-argument callable")
    call, g = fn, None
    if graph:
        s = torch.cuda.Stream()
        s.wait_stream(torch.cuda.current_stream())
        with torch.cuda.stream(s):
            for _ in range(3):
                fn()
        torch.cuda.current_stream().wait_stream(s)
        g = torch.cuda.CUDAGraph()
        with torch.cuda.graph(g):
            fn()
        call = g.replay
    return {"spec": spec, "fn": fn, "call": call, "graph": g, "setup_bytes": setup_bytes}


def warmup(torch, calls, secs: float, flush) -> tuple[float, int]:
    """Warm up by time: JIT, autotuning, allocator and clocks need seconds, not a fixed number of calls."""
    t0, n = time.perf_counter(), 0
    while time.perf_counter() - t0 < secs or n < 3:
        for c in calls:
            if flush is not None:
                flush.zero_()
            c()
        n += 1
        if n % 10 == 0:
            torch.cuda.synchronize()
    torch.cuda.synchronize()
    return time.perf_counter() - t0, n


def per_call_s(torch, call, flush, n: int = 5) -> float:
    torch.cuda.synchronize()
    t0 = time.perf_counter()
    for _ in range(n):
        if flush is not None:
            flush.zero_()
        call()
    torch.cuda.synchronize()
    return (time.perf_counter() - t0) / n


def timed(torch, call, n: int, flush, pad_cycles: int = 0):
    """n event-bracketed iterations; returns per-iteration ms, host launch stamps, and the window's start and end.
    pad_cycles > 0 puts a GPU sleep before each iteration's start event, so the host can queue the whole callable
    before the GPU reaches it and the events measure GPU execution without launch gaps."""
    starts = [torch.cuda.Event(enable_timing=True) for _ in range(n)]
    ends = [torch.cuda.Event(enable_timing=True) for _ in range(n)]
    host = []
    torch.cuda.synchronize()
    t0 = time.perf_counter()
    for i in range(n):
        if flush is not None:
            flush.zero_()
        if pad_cycles:
            torch.cuda._sleep(pad_cycles)
        host.append(time.perf_counter())
        starts[i].record()
        call()
        ends[i].record()
    torch.cuda.synchronize()
    t1 = time.perf_counter()
    return [s.elapsed_time(e) for s, e in zip(starts, ends)], host, t0, t1


def mib(n: int) -> str:
    return f"{n / 2**20:.0f} MiB" if n >= 2**20 else f"{n / 2**10:.0f} KiB"


def iters_for(a, per_call: float) -> int:
    """Enough iterations to fill --min-time-s (with margin), so short work still gets a timing window with clock
    samples and a usable energy reading."""
    return max(a.iters, min(int(1.2 * a.min_time_s / max(per_call, 1e-7)) + 1, 100_000))


def pad_cycles_for(torch, calls, sampler) -> int:
    """GPU sleep long enough for the host to queue one call: twice the slowest host time per call, plus 20 us,
    in cycles at the maximum SM clock (a lower clock only makes the sleep longer)."""
    host_us = 0.0
    for c in calls:
        torch.cuda.synchronize()
        t0 = time.perf_counter()
        for _ in range(20):
            c()
        host_us = max(host_us, (time.perf_counter() - t0) / 20 * 1e6)
        torch.cuda.synchronize()
    mhz = 2000
    if sampler.ok:
        try:
            mhz = sampler.nv.nvmlDeviceGetMaxClockInfo(sampler.h, sampler.nv.NVML_CLOCK_SM)
        except Exception:
            pass
    return int((2 * host_us + 20) * mhz)


def ratio_ci(pairs: list[float], n: int = 4000, seed: int = 0) -> tuple[float, float]:
    """95% bootstrap interval for the median of the per-pair B/A ratios (pairs resampled with replacement)."""
    import random
    rng = random.Random(seed)
    k = len(pairs)
    meds = [pct([pairs[rng.randrange(k)] for _ in range(k)], .5) for _ in range(n)]
    return pct(meds, .025), pct(meds, .975)


def relaxed_checks(a) -> list[str]:
    """Settings that weaken the measurement or the output check; recorded in every result so they can't become
    silent habits."""
    r = []
    if a.allow_mismatch:
        r.append("--allow-mismatch (outputs may differ)")
    if a.rtol is not None or a.atol is not None:
        r.append(f"custom output tolerance (rtol {a.rtol}, atol {a.atol})")
    if a.warmup_s < 1:
        r.append(f"--warmup-s {a.warmup_s} (under 1 s)")
    if a.min_time_s < 1:
        r.append(f"--min-time-s {a.min_time_s} (under 1 s)")
    if a.target_b and a.blocks < 8:
        r.append(f"--blocks {a.blocks} (under 8 pairs)")
    return r


def driver_version(sampler) -> str:
    if not sampler.ok:
        return ""
    try:
        v = sampler.nv.nvmlSystemGetDriverVersion()
        return v.decode() if isinstance(v, bytes) else str(v)
    except Exception:
        return ""


def compare_runs(path_a: str, path_b: str) -> int:
    """Check whether two --json results from separate runs can be compared, and show their ratio."""
    ra, rb = (json.load(open(p)) for p in (path_a, path_b))
    if "median_ms" not in ra or "median_ms" not in rb:
        sys.exit("--compare-runs takes two single-target --json results")
    problems = []
    for key, label in (("gpu", "GPU model"), ("gpu_uuid", "physical GPU (UUID)"), ("torch", "torch"),
                       ("cuda", "CUDA"), ("driver", "driver"), ("mode", "mode")):
        if ra.get(key) != rb.get(key):
            problems.append(f"{label}: {ra.get(key)} vs {rb.get(key)}")
    ca, cb = ra.get("sm_clock_mhz"), rb.get("sm_clock_mhz")
    if ca and cb and abs(ca[1] - cb[1]) / ca[1] > SETTLE:
        problems.append(f"median SM clock: {ca[1]:.0f} vs {cb[1]:.0f} MHz")
    for name, r in (("A", ra), ("B", rb)):
        if r.get("relaxed"):
            problems.append(f"{name} ran with relaxed checks: " + ", ".join(r["relaxed"]))
    ta, tb = ra.get("time_unix"), rb.get("time_unix")
    apart = abs(tb - ta) / 3600 if ta and tb else None
    ratio = rb["median_ms"] / ra["median_ms"]
    print(f"A {path_a}: {ra.get('target', '?')}  median {ra['median_ms']:.4g} ms  on {ra.get('gpu')} {ra.get('gpu_uuid')}")
    print(f"B {path_b}: {rb.get('target', '?')}  median {rb['median_ms']:.4g} ms  on {rb.get('gpu')} {rb.get('gpu_uuid')}")
    print(f"B/A time {ratio:.4g}" + (f"; runs {apart:.1f} h apart" if apart is not None else "; run times unknown"))
    if problems:
        print("NOT COMPARABLE as a code change: " + "; ".join(problems))
    else:
        print("same GPU and setup, but separate runs: drift between them isn't cancelled")
    print("for a claim about the code, time both in one process: bench.py A.py:setup B.py:setup")
    return 1 if problems else 0


def host_ms_per_call(host: list[float]) -> float | None:
    """Median host time between launches over the first iterations, before the launch queue can fill and make
    the host wait on the GPU."""
    d = [(host[i + 1] - host[i]) * 1000 for i in range(min(len(host) - 1, 50))]
    return pct(d, .5) if d else None


def clock_summary(win) -> tuple[dict, list[str]]:
    if not win:
        return {}, []
    clocks = [r[1] for r in win]
    med = pct(clocks, .5)
    out = {"sm_clock_mhz": [min(clocks), med, max(clocks)],
           "power_w": [min(r[2] for r in win), max(r[2] for r in win)],
           "temp_c": [min(r[3] for r in win), max(r[3] for r in win)]}
    limits = 0
    for r in win:
        limits |= r[4]
    varied = med and (max(clocks) - min(clocks)) / med > SETTLE
    warns = []
    if limits & LIMIT_BITS:
        warns.append(f"clocks were held down by the power or temperature limit during timing (reasons 0x{limits:x}"
                     + (f", SM {min(clocks)}-{max(clocks)} MHz" if varied else "") + "): normal for heavy work at "
                     "full power, but the time depends on the card's limit and cooling; report the clock range")
    elif varied:
        warns.append(f"SM clock varied {min(clocks)}-{max(clocks)} MHz during timing: not settled; "
                     f"lengthen --warmup-s (or lock clocks, where the host allows it)")
    return out, warns


def stats(ms: list[float]) -> dict:
    return {"median_ms": pct(ms, .5), "p10_ms": pct(ms, .1), "p90_ms": pct(ms, .9), "min_ms": min(ms),
            "max_ms": max(ms)}


def arm_checks(arm: dict, a, l2: int, lag: tuple[float, float], prefix: str = "") -> tuple[list[str], list[str]]:
    warns, notes = [], []
    lag_ms, evt_ms = lag
    if lag_ms > max(0.05, 0.1 * evt_ms):
        warns.append(f"{prefix}work keeps running {lag_ms:.3g} ms after the timed stream finishes (event time "
                     f"{evt_ms:.3g} ms): the callable uses other streams that the events don't cover; make the "
                     "current stream wait for them inside the callable")
    if not a.cold and 0 < arm["setup_bytes"] < l2:
        notes.append(f"{prefix}setup allocated {mib(arm['setup_bytes'])}, which fits in the {mib(l2)} L2: hot timings read from cache; use --cold or larger inputs for "
                     "memory-bound numbers")
    h, med = arm.get("host_ms_per_call"), arm["median_ms"]
    if not a.graph and not a.pad and h is not None and h > 0.5 * med:
        notes.append(f"{prefix}the host spends {h:.3g} ms per call (launching, or waiting inside the callable) "
                     f"against {med:.3g} ms of GPU time: the GPU likely waits on the host between kernels; --pad "
                     "times GPU execution alone and --graph removes the launches; a large drop means the eager "
                     "time is mostly launch overhead")
    return warns, notes


def compare_outputs(torch, A: dict, B: dict, a) -> tuple[str, str | None]:
    """Run each callable once and compare B's output with A's. Returns (status, detail)."""
    oa, ob = A["fn"](), B["fn"]()
    torch.cuda.synchronize()
    if oa is None or ob is None:
        return "not compared", "a callable returned None; return the result to have it checked"
    kw = {} if a.rtol is None and a.atol is None else {"rtol": a.rtol or 0.0, "atol": a.atol or 0.0}
    try:
        torch.testing.assert_close(ob, oa, **kw)
        return "match", None
    except AssertionError as e:
        lines = [ln.strip() for ln in str(e).splitlines() if ln.strip()]
        return "differ", "; ".join(lines[:4])
    except Exception as e:
        return "not compared", f"{type(e).__name__}: {str(e).splitlines()[0] if str(e) else ''}"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("target", nargs="?", help="MODULE.py:SETUP")
    ap.add_argument("target_b", nargs="?", help="second MODULE.py:SETUP to compare against the first, interleaved")
    ap.add_argument("--warmup-s", type=float, default=2.0, help="seconds of warmup before timing (default 2)")
    ap.add_argument("--iters", type=int, default=200, help="minimum timed iterations per target (default 200)")
    ap.add_argument("--min-time-s", type=float, default=1.0,
                    help="time each target at least this long, raising the iteration count for short work (default 1 s)")
    ap.add_argument("--blocks", type=int, default=20, help="with two targets: ABBA block pairs (default 20)")
    ap.add_argument("--allow-mismatch", action="store_true",
                    help="with two targets: time them even if their outputs differ")
    ap.add_argument("--pad", action="store_true",
                    help="sleep the GPU before each iteration so launch gaps aren't timed (GPU execution only)")
    ap.add_argument("--compare-runs", nargs=2, metavar="JSON",
                    help="check two single-target --json results from separate runs; no GPU needed")
    ap.add_argument("--rtol", type=float, help="with two targets: relative tolerance for the output check")
    ap.add_argument("--atol", type=float, help="with two targets: absolute tolerance for the output check")
    ap.add_argument("--cold", action="store_true", help="flush L2 before each iteration")
    ap.add_argument("--graph", action="store_true", help="time CUDA-graph replays of the callable")
    ap.add_argument("--device", type=int, default=0)
    ap.add_argument("--out", help="write per-iteration times (ms) and SM clock to this CSV")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if a.compare_runs:
        return compare_runs(*a.compare_runs)
    if not a.target:
        ap.error("give MODULE.py:SETUP (or --compare-runs A.json B.json)")

    import torch
    if not torch.cuda.is_available():
        sys.exit("no CUDA device visible to torch")
    torch.cuda.set_device(a.device)
    dev = torch.device("cuda", a.device)
    props = torch.cuda.get_device_properties(dev)
    l2 = getattr(props, "L2_cache_size", 0) or 64 * 2**20

    specs = [a.target] + ([a.target_b] if a.target_b else [])
    arms = [prepare(torch, dev, s, tag, a.graph) for s, tag in zip(specs, "AB")]
    flush = torch.empty(2 * l2, dtype=torch.uint8, device=dev) if a.cold else None

    sampler = Sampler(a.device)
    sampler.start()
    warm_s, n_warm = warmup(torch, [x["call"] for x in arms], a.warmup_s, flush)
    pad = pad_cycles_for(torch, [x["call"] for x in arms], sampler) if a.pad else 0

    res = {"gpu": props.name, "gpu_uuid": str(getattr(props, "uuid", "")), "torch": torch.__version__,
           "cuda": torch.version.cuda,
           "mode": ("graph" if a.graph else "eager") + (", padded" if a.pad else "") + (", cold L2" if a.cold else ", hot L2"),
           "time_unix": int(time.time()), "driver": driver_version(sampler),
           "command": " ".join(shlex.quote(x) for x in sys.argv), "relaxed": relaxed_checks(a),
           "warmup_s": round(warm_s, 3), "warmup_rounds": n_warm}
    warns, notes = [], []
    rows = []  # (arm, block, iter, ms, clock) for --out

    def nearest_clock(win, ht):
        near = min(win, key=lambda r: abs(r[0] - ht)) if win else None
        return near[1] if near else ""

    if len(arms) == 1:
        arm = arms[0]
        lag = (0.0, 0.0) if a.graph else side_stream_lag_ms(torch, arm["call"])
        # per-call time measured after warmup, at the clocks the timed run will see
        iters = iters_for(a, per_call_s(torch, arm["call"], flush))
        e0 = sampler.energy_mj()
        ms, host, t0, t1 = timed(torch, arm["call"], iters, flush, pad)
        e1 = sampler.energy_mj()
        sampler.stop_flag.set()
        sampler.join(timeout=1)
        win = sampler.window(t0, t1)
        rows = [("A", 0, i, m, nearest_clock(win, ht)) for i, (m, ht) in enumerate(zip(ms, host))]
        arm.update(stats(ms), host_ms_per_call=host_ms_per_call(host))
        res.update(target=arm["spec"], iters=iters, **stats(ms), wall_ms_per_iter=(t1 - t0) * 1000 / iters,
                   host_ms_per_call=arm["host_ms_per_call"])
        if e0 is not None and e1 is not None and e1 >= e0:
            joules = (e1 - e0) / 1000
            res.update(energy_j=joules, j_per_iter=joules / iters, avg_power_w=joules / (t1 - t0))
            if a.cold:
                notes.append("energy includes the L2 flushes between iterations")
            if a.pad:
                notes.append("energy and wall time include the padding sleeps")
            if t1 - t0 < 1.0:
                warns.append("timing window under 1 s: the energy counter updates about every 100 ms, so energy is rough")
        cs, cw = clock_summary(win)
        res.update(cs)
        warns += cw
        w, n = arm_checks(arm, a, l2, lag)
        warns += w
        notes += n
        few = len(win) < 5
    else:
        A, B = arms
        status, detail = compare_outputs(torch, A, B, a)
        res.update(targets={"A": A["spec"], "B": B["spec"]}, outputs=status)
        if status == "differ":
            msg = (f"outputs differ (B vs A): {detail}; a faster wrong answer isn't a speedup; if the difference "
                   "is expected (other precision or algorithm), set --rtol/--atol and say so")
            if not a.allow_mismatch:
                sampler.stop_flag.set()
                print("STOPPED: " + msg + " (--allow-mismatch times them anyway)", file=sys.stderr)
                return 2
            warns.append(msg)
        elif detail:
            notes.append(f"outputs not compared: {detail}")
        lags = {x["spec"]: ((0.0, 0.0) if a.graph else side_stream_lag_ms(torch, x["call"])) for x in arms}
        nb = max(1, a.blocks)
        # each arm gets its own count, so a fast arm doesn't make a slow one run for minutes
        per_block = {name: max(1, math.ceil(iters_for(a, per_call_s(torch, x["call"], flush)) / nb))
                     for name, x in (("A", A), ("B", B))}
        # the checks above left the GPU idle briefly and clocks rise when idle: settle them again before timing
        warmup(torch, [A["call"], B["call"]], min(0.5, a.warmup_s), flush)
        data = {"A": [], "B": []}   # per block: (ms list, host stamps, t0, t1)
        for k in range(nb):
            order = (("A", A), ("B", B)) if k % 2 == 0 else (("B", B), ("A", A))
            for name, x in order:
                data[name].append(timed(torch, x["call"], per_block[name], flush, pad))
        sampler.stop_flag.set()
        sampler.join(timeout=1)
        res.update(blocks=nb, iters_per_block=per_block, iters_per_arm={k: nb * v for k, v in per_block.items()},
                   order="ABBA")
        all_win = []
        for name, x in (("A", A), ("B", B)):
            ms = [m for blk in data[name] for m in blk[0]]
            win = [r for blk in data[name] for r in sampler.window(blk[2], blk[3])]
            all_win += win
            x.update(stats(ms), host_ms_per_call=host_ms_per_call(data[name][0][1]))
            cs, cw = clock_summary(win)
            res[name] = {**stats(ms), "host_ms_per_call": x["host_ms_per_call"], **cs}
            warns += [f"{name}: {w}" for w in cw]
            w, n = arm_checks(x, a, l2, lags[x["spec"]], prefix=f"{name}: ")
            warns += w
            notes += n
            for k, blk in enumerate(data[name]):
                rows += [(name, k, i, m, nearest_clock(win, ht)) for i, (m, ht) in enumerate(zip(blk[0], blk[1]))]
        pair = [pct(b[0], .5) / pct(aa[0], .5) for aa, b in zip(data["A"], data["B"])]
        lo, hi = ratio_ci(pair)
        verdict = ("B faster" if hi < 1 else "B slower" if lo > 1 else "no clear difference")
        res["ratio_b_over_a"] = {"medians": res["B"]["median_ms"] / res["A"]["median_ms"],
                                 "pairs_median": pct(pair, .5), "ci95": [lo, hi], "pairs_min": min(pair),
                                 "pairs_max": max(pair), "verdict": verdict}
        if nb < 8:
            notes.append(f"only {nb} block pairs: the interval is rough; use --blocks 20 or more")
        ca, cb = res["A"].get("sm_clock_mhz"), res["B"].get("sm_clock_mhz")
        if ca and cb and abs(ca[1] - cb[1]) / ca[1] > SETTLE:
            notes.append(f"A ran at a median {ca[1]:.0f} MHz, B at {cb[1]:.0f} MHz: under a power limit the "
                         "heavier arm runs at lower clocks (part of its real cost); report both")
        few = len(all_win) < 5

    if sampler.ok and few:
        warns.append("timing window shorter than ~0.1 s: few clock samples; raise --min-time-s")
    if not sampler.ok:
        warns.append(f"no clock samples (NVML unavailable): clocks unknown ({getattr(sampler, 'err', '')})")
    others = sampler.other_processes()
    if others > 0:
        warns.append(f"{others} other process(es) are using this GPU")
    res["warnings"] = warns
    res["notes"] = notes

    if a.out:
        with open(a.out, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["arm", "block", "iter", "ms", "sm_clock_mhz"])
            for arm_name, k, i, m, c in rows:
                w.writerow([arm_name, k, i, f"{m:.6f}", c])
    if a.json:
        print(json.dumps(res, indent=1))
        return 0

    def line(r: dict) -> str:
        s = (f"median {r['median_ms']:.4g} ms  p10 {r['p10_ms']:.4g}  p90 {r['p90_ms']:.4g}  "
             f"min {r['min_ms']:.4g}  max {r['max_ms']:.4g}")
        if r.get("host_ms_per_call") is not None:
            s += f"   host {r['host_ms_per_call']:.3g} ms/call"
        return s

    def clocks_line(r: dict) -> str | None:
        c = r.get("sm_clock_mhz")
        if not c:
            return None
        return (f"SM clock {c[0]}-{c[2]} MHz (median {c[1]:.0f}), power {r['power_w'][0]:.0f}-{r['power_w'][1]:.0f} W, "
                f"temperature {r['temp_c'][0]}-{r['temp_c'][1]} C")

    print(f"{res['gpu']} {res['gpu_uuid']}  driver {res['driver'] or '?'}  torch {res['torch']}  CUDA {res['cuda']}  "
          f"{res['mode']}")
    if res["relaxed"]:
        print("RELAXED CHECKS: " + "; ".join(res["relaxed"]))
    if len(arms) == 1:
        print(f"warmup {res['warmup_s']} s ({n_warm} calls); {res['iters']} timed iterations")
        print(line(res) + f"   wall {res['wall_ms_per_iter']:.4g} ms/iter")
        if clocks_line(res):
            print(clocks_line(res))
        if "energy_j" in res:
            print(f"energy {res['energy_j']:.4g} J whole GPU ({res['j_per_iter'] * 1000:.4g} mJ/iter, "
                  f"average {res['avg_power_w']:.0f} W)")
    else:
        print(f"warmup {res['warmup_s']} s ({n_warm} rounds of A and B); {res['blocks']} block pairs in ABBA order")
        for name in "AB":
            print(f"{name} {res['targets'][name]}  ({res['iters_per_arm'][name]} iterations, "
                  f"{res['iters_per_block'][name]} per block)")
            print("  " + line(res[name]))
            if clocks_line(res[name]):
                print("  " + clocks_line(res[name]))
        r = res["ratio_b_over_a"]
        print(f"B/A time {r['pairs_median']:.4g}, 95% interval {r['ci95'][0]:.4g}-{r['ci95'][1]:.4g} "
              f"({res['blocks']} block pairs, range {r['pairs_min']:.4g}-{r['pairs_max']:.4g}): {r['verdict']}; "
              f"outputs: {res['outputs']}")
    for w in warns:
        print("WARNING: " + w)
    for n in notes:
        print("note: " + n)
    if a.out:
        print(f"per-iteration times: {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
