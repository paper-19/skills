# Running jobs on Modal: concurrency, hangs, and what's running

What happens once jobs are running: how many run at once, how a hung job is stopped, and how to tell hung from
slow. Money is in `cost.md`.

## Contents

1. Concurrency: the workspace GPU limit
2. The watchdog
3. Hung or slow?
4. Long requests at once on one server

## 1. Concurrency: the workspace GPU limit

Concurrency is counted in GPUs across the workspace, and the real limit can be lower than published.
Neither the CLI nor the API reports it. Tested in December 2026 on a Starter-credit workspace
(`assets/concurrency_probe.py`, 12 T4 inputs across two functions, about $0.15):
- the limit was **5 GPUs**, not 10; measure yours and record it as `gpu_limit` in `modal-gpu.json`;
- a `"H100:8"` container uses 8 of the limit, so multi-GPU jobs exhaust it fast;
- inputs over the limit **queue**, they don't fail: twelve 60-second inputs ran as waves of 5;
- **no fair sharing**: the function that asked first got all 5 GPUs, and the other got none until it finished.
  Cap fan-out with `max_containers=` (e.g. half the limit) on any GPU function you `.map()` or `.spawn()` in a loop, so
  one sweep can't stall every other GPU job;
- queued work then pays its own cold start (about a minute per T4 container in the test), so a queued job's
  wait is the running job's remainder plus a startup;
- **idle warm containers hold their slots**: with `scaledown_window=300` on one function, a second function's
  inputs waited 383 s after the first one's work ended (300 s of idle containers, then a cold start), against
  about 100 s with `scaledown_window=2`. A long window bills the idle GPU *and* blocks your other GPU jobs;
  for batch work keep it short (2 s is the minimum) unless the next call is seconds away.
Per function: at most 4,000 containers; per `.map()`, 1,000 inputs in flight.

Check it while jobs run: `modal_lookup.py running --probe` shows GPUs in use against `gpu_limit` (default:
the published 10) and containers against 250.

## 2. The watchdog

A hung job (stuck in an NCCL wait, a deadlock, a stalled download or compile) looks alive and bills until the
timeout: a 60-minute B200 timeout is $7.49, while a 10-minute load limit that catches the same hang is $1.25.

```python
with ledger.run("graphs-b1", gpu="B200", volume=results, stall_s=600) as rec:
    with rec.phase("load", max_s=1200):   # past 20 min in this phase: hung
        model = load_model(...)
    for i in range(20):
        ...
        rec.beat(iteration=i)              # progress; resets the stall_s timer
```

On a hang it writes the record as `"hung"` (with the phase and the last progress) and raises `ledger.Hung` in the
main thread. If the main thread is stuck in native code (a CUDA or NCCL call) and doesn't unwind within `grace_s`
(30 s), it cancels the Modal call with `FunctionCall.cancel(terminate_containers=True)`. Exiting the process is
the last resort.

**Never end a hang by exiting the process.** Modal treats a process that exits on its own as a crashed container
and reruns the input: in testing (modal 1.7, no `retries=`), a function that exited with status 3 ran **8 times**.
On a GPU that's eight hangs billed instead of one. A cancelled call isn't retried. The watchdog captures the call
id in the main thread, because `modal.current_function_call_id()` returns nothing in other threads. In a `.map()`
the call is the whole map, so a hard hang cancels every input.

Set limits from the ledger's phase times (two to three times the usual), not guesses. First runs include JIT
builds and are slower (`cost.md` §1), and so are slow hosts: the record's `host` shows which.

Records are written at start (`"status": "running"`) and rewritten at the end (`ok`, `error`, `hung`), so a run
killed from outside still shows up in `spend` as started but never finished. Each record holds the phase times,
the last progress, the GPUs `nvidia-smi` saw and the host (`host_info()`: CPU count, driver, a pure-Python timing,
one bare kernel launch, about 5 s at the start), so `spend` can flag runs whose hosts differ.

## 3. Hung or slow?

A run that's taking longer than usual is either slow (still making progress) or hung (not). Stopping a slow run
wastes what it has done; leaving a hung one bills until the timeout. Look before deciding:

1. **What's running and what it costs:** `modal_lookup.py running --probe --older-than <usual minutes>`. Per
   container: age, GPU, three utilization samples two seconds apart, and the cost so far at current rates.
2. **Is the GPU working?** Utilization above 0 in the samples means it's computing. 0% in every sample means it's
   waiting: hung, or legitimately busy off the GPU (downloading, loading weights, compiling or JIT-building
   kernels, which many frameworks do on first use).
3. **Is there output?** `modal app logs <app-id> --since 10m`. A JIT build or download logs progress; a hang is
   silent. Note the time of the last line.
4. **Where is it stuck?** `modal shell <container-id>` opens a debug shell in the running container (with
   `py-spy`): `ps aux` to find the Python process, then `py-spy dump --pid <pid>` for every thread's stack. Stuck
   in `nccl`/`cudaStreamSynchronize`/a lock: hung. In `snapshot_download` or a compiler: slow.
5. **Decide.** Hung: `modal app stop <app-id>`, then fix the cause and add a phase limit that would have caught
   it. Slow: let it run, and raise that phase's `max_s` (or fix the startup cost, `cost.md` §1).

| Sign | Likely | Do |
| --- | --- | --- |
| GPU 0%, no log output for minutes, stack in NCCL or a lock | hung | stop; add `max_s`/`stall_s` |
| GPU 0%, logs show download, load or JIT build | slow startup | wait; cache it on a Volume (`cost.md` §1) |
| GPU busy, no new results | slow or a far bigger shape than intended | check the shape and the last `rec.beat()` progress |
| Container older than its timeout should allow | billing until the timeout or a retry | `running` again; stop if it's a retry of the same failure |
| `spend` lists a run that started but never finished | it was killed (timeout, preemption, stop) | find it in `modal app logs`; add a watchdog limit |

## 4. Long requests at once on one server

This is concurrency inside one container, separate from the GPU limit in §1. A server that keeps each request's
state in a GPU cache (a KV cache, for text generation) can hold only so many long requests. Past that it evicts
state and recomputes it, so the GPU looks busy while requests crawl.

Before sending several at once:

    safe number at once = cache size in tokens ÷ longest request in tokens, rounded down

- **Cache size**: what the server reports at startup, after the weights have loaded, on the GPU you will use. It
  changes with the card and the memory settings.
- **Longest request**: input plus the most it may generate. For a conversation, its length at the **last** turn,
  since each turn carries the ones before it.
- **Below 1**, even one request doesn't fit: shorten it, or use more memory.

For example, a 200,000-token cache and conversations that grow to 60,000 tokens: 3 at once, not 4. Requests that
share a long common prefix may fit in greater numbers; treat that as something to measure, not assume.

**Warning sign: a falling cache hit rate** as a run goes on, usually with evictions or preemptions in the server's
log. Log the rate with the run's progress, and if it falls, lower the number at once instead of waiting it out.
