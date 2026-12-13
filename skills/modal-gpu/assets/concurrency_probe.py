"""Measure your workspace's real GPU concurrency on Modal (about $0.10-0.20 on T4s).

Modal publishes plan limits (Starter: 10 GPUs at once), but the CLI and API don't report a workspace's
actual limit, and it can be lower: one Starter-credit workspace tested in December 2026 got 5. This
starts more T4 inputs than the limit across two functions and reports how many ran at once:

    modal run concurrency_probe.py               # 6 inputs per function, 12 in all
    modal run concurrency_probe.py --per-fn 8 --hold-s 45

Then record it as "gpu_limit" in the workspace's modal-gpu.json. Make sure nothing else is
using GPUs while it runs.
"""

import os
import time

import modal

app = modal.App("concurrency-probe")


def _hold(seconds: int):
    start = time.time()
    time.sleep(seconds)
    return start, time.time(), os.environ.get("MODAL_TASK_ID", "?")


@app.function(gpu="T4", timeout=600, scaledown_window=2)  # release GPU slots as soon as work ends
def hold_a(seconds: int) -> tuple:
    return _hold(seconds)


@app.function(gpu="T4", timeout=600, scaledown_window=2)
def hold_b(seconds: int) -> tuple:
    return _hold(seconds)


@app.local_entrypoint()
def main(per_fn: int = 6, hold_s: int = 45):
    t0 = time.time()
    calls = [("a", hold_a.spawn(hold_s)) for _ in range(per_fn)] + [("b", hold_b.spawn(hold_s)) for _ in range(per_fn)]
    rows = [(fn, *c.get()) for fn, c in calls]
    # Peak overlap of [start, end) intervals = how many inputs ran at once.
    events = sorted([(s, 1) for _, s, _, _ in rows] + [(e, -1) for _, _, e, _ in rows])
    peak = cur = 0
    for _, d in events:
        cur += d
        peak = max(peak, cur)
    for fn, s, e, task in sorted(rows, key=lambda r: r[1]):
        print(f"{fn}: ran +{s - t0:5.0f} s to +{e - t0:5.0f} s on {task}")
    n_a = len({r[3] for r in rows if r[0] == "a"})
    n_b = len({r[3] for r in rows if r[0] == "b"})
    print(f"\npeak GPUs at once: {peak} (of {2 * per_fn} requested); containers: a={n_a}, b={n_b}; "
          f"wall {time.time() - t0:.0f} s")
    print(f"If {peak} < {2 * per_fn}, the extra inputs queued: your workspace limit is about {peak}. "
          f'Set "gpu_limit": {peak} in modal-gpu.json.')
