---
name: gpu-profiling
description: Time and profile NVIDIA GPU work so the numbers mean what they're taken to mean. Separates timing (is it faster?) from profiling (why?), because profilers change what they measure. Covers steady-state capture (warmup, JIT and autotuning, clocks settling), hot versus cold caches, clock and power state, launch overhead and CUDA graphs, and reading Nsight Systems timelines, Nsight Compute kernel reports and torch.profiler traces; triages time into overhead, memory and compute, and judges efficiency against the right peak (MFU, decode bandwidth); and handles hosted and cloud GPUs (substituted models, no clock locking). Use when benchmarking a kernel, model step or serving path on a GPU, comparing two GPU implementations, running nsys, ncu or torch.profiler, reading .nsys-rep, .ncu-rep or Chrome traces, or when GPU numbers disagree between tools or runs. Includes `scripts/gpu_env.py` (GPU state snapshot) and `scripts/bench.py` (CUDA-event timer with clock sampling; interleaved A/B).
---

# GPU profiling

Get GPU numbers that can be trusted, and explanations that point at the real cause.

## Rules

1. **Time without a profiler; profile to explain.** Timings come from CUDA events or a synchronised wall clock with no
   profiler attached. Nsight Compute locks clocks, flushes caches and runs kernels one at a time; Nsight Systems and
   torch.profiler add a cost to every launch. If a profiler shows a gain, re-time it without one before reporting it.
   Two profiled runs aren't slowed equally, and which one is slowed more depends on the trace settings: don't state
   the direction of the bias unless you measured it.
2. **Measure steady state, and say what was excluded.** Warm up by time (1-3 s or more) until JIT, autotuning and
   clocks settle. Cold start is its own number: measure and label it separately.
3. **State the cache state.** Hot (data left in L2 from the last call) and cold are different claims. Inputs smaller
   than L2 (40 MB on A100, 50 MB on H100) are read from cache; use the real size, or flush.
4. **Record the clocks**: SM clock, power, temperature and any throttling during the timed run.
5. **One GPU state for both arms.** Same card, process, precision settings (TF32 is off in pip PyTorch and on in NGC
   containers) and background load, with A and B interleaved. Time a gain built from several steps as original against
   final, not as a product of step ratios; confirm a winner picked from many attempts with a fresh run.
6. **Check outputs, not only times.** Compare the two versions before timing, and not only on random input: include
   the edge cases the real data has. Read both versions for anything one handles and the other doesn't, and tell the
   user what differs.
7. **Never invent a metric.** If a tool fails or lacks permission, say so and use another. Don't estimate a counter that
   wasn't collected.
8. **A sound result is sound.** When the setup holds up, say so and stop; limit the claim to the shape, dtype and GPU
   measured.

## Finding the cause

Locate first with Nsight Systems or torch.profiler (where does wall time go?), then explain the top kernels with
Nsight Compute, then re-time any change as above.

| Sign | Regime | Next |
|---|---|---|
| GPU idle between kernels; many kernels under ~10 µs | Overhead | Fewer launches: fusion, CUDA graphs; `references/launch-overhead.md` |
| Memory throughput near peak, compute low | Memory-bound | Fewer bytes: fusion, layout, lower precision |
| Compute throughput near peak | Compute-bound | Better instructions (tensor cores), less work |
| Both low, GPU busy | Latency-bound | Occupancy, stalls, launch shape; `references/ncu.md` |
| Gaps at synchronisations, copies, data loading | Host or pipeline | Overlap, pinned memory, async copies |

Judge efficiency against the right peak: the dense peak at the accumulate precision used, or bandwidth for
memory-bound work such as decode (`references/ml-workloads.md`).

Easy to miss:

- **Events cover one stream.** Work on other streams isn't in the time unless the timed stream waits for it.
- **Builds without native code for the GPU** compile PTX at first launch: look for its `sm_XY` in
  `torch.cuda.get_arch_list()`, not just `compute_XY`.
- **Tool defaults and options change between versions** (Nsight Compute's clock control, Nsight Systems' trace method,
  vLLM's profiler flag): the references say what changed; check `--help` for the installed version.
- **If ncu and nsys durations differ by more than about 2×**, check clock, cache and replay settings.
- **Frameworks fall back to slower kernels silently** when a GPU or input lacks a fast path: name the attention, GEMM
  or quantisation backend that ran, from the startup log or the kernel names in a trace.

## Hosted and cloud GPUs

Rented GPUs and containers add their own traps:

- **The GPU may not be the one requested.** Hosts substitute or upgrade variants (a newer model, more memory).
  Request the exact model when benchmarking, and record the GPU name and UUID with every run.
- **Separate jobs land on different physical GPUs,** which differ by several percent even within one model.
  Compare A and B inside one process, interleaved; a claim about runs needs several jobs, not one.
  `bench.py --compare-runs` says whether two results from separate jobs can be compared at all.
- **Cold start is its own number.** Container or VM start, image and model load, compilation and graph capture
  come before steady state; measure them separately and label them.
- **No host admin.** Clocks can't be locked, so ncu's default clock control fails ("Failed to lock GPU clock
  frequencies"): use `--clock-control none` and record the SM frequency ncu reports. Performance counters may
  also be blocked (`ERR_NVGPUCTRPERM`; `gpu_env.py` reports it): root in the container isn't enough, it takes the
  host's driver option or a container started with `CAP_SYS_ADMIN`. Without either, use nsys CUDA tracing or
  torch.profiler, and run ncu on a machine whose driver you control if kernel metrics are needed.
- **Containers see only their own processes.** An empty process list from `nvidia-smi` doesn't prove the GPU
  is free.
- **Container files disappear when the job ends.** Write traces, reports and raw timings to persistent storage.

## Reporting

One line per number, plus the setup, with the raw per-iteration timings kept in a file and cited by path:

> step time 18.4 ms (median of 200, p10-p90 18.1-18.9), hot L2, warmup 3 s, SM clock 1965-1980 MHz, H100 SXM
> (GPU-3f2a…), driver 570.xx, CUDA 12.8, torch 2.x, timed region: forward + backward, batch 8 × 2048, bf16.
> Raw: `run-17/times.csv`.

Comparisons give both absolute numbers, the ratio with its interval, and both arms' clocks. A ratio whose interval
includes 1 is "no clear difference". A remembered or summarised number is not a baseline.

## Scripts

**To hand over or keep a benchmark, reuse `bench.py`; don't rewrite it.** Put a short setup file (one SETUP per version)
next to a copy of `bench.py`, and give the command that runs them. The setup file can import the project's own modules
from its folder.

Both need an NVIDIA GPU. `gpu_env.py` uses only the standard library and `nvidia-smi`; `bench.py` needs torch
and `nvidia-ml-py` (`uv run` installs them; on a machine with torch already, use that environment).

```
gpu_env.py [--json]
    GPU and UUID, driver, CUDA, clocks (current, max, locked), power and limit, temperature, throttle reasons,
    persistence mode, other processes on the GPU, counter access (for ncu), nsys/ncu/nvcc versions
bench.py MODULE.py:SETUP [B.py:SETUP] [--warmup-s 2] [--iters 200] [--cold] [--graph] [--pad] [--out times.csv] [--json]
    SETUP() returns a zero-argument callable to time (it allocates inputs once). Per-iteration CUDA-event times,
    SM clock, power and temperature sampled during the run; summary with median, p10, p90 and clock range;
    whole-GPU energy per iteration; flags unsettled or power-limited clocks, other processes, work left running
    on other streams, inputs that fit in L2, and host time per call close to the GPU time (launch-bound).
    --cold flushes L2 before each iteration; --graph captures the callable in a CUDA graph to remove launch
    overhead; --pad lets the host queue each call first, timing GPU execution without launch gaps. With a second
    target: same seed for both setups, shared warmup, outputs compared (stops on a mismatch unless
    --allow-mismatch), ABBA blocks, each arm's median and clocks, the B/A ratio with a 95% bootstrap interval,
    and a verdict (faster or slower only when the interval excludes 1).
bench.py --compare-runs A.json B.json
    Whether two results from separate runs can be compared at all: GPU model and UUID, versions, mode, clocks,
    time apart. Exits 1 when they can't.
```

## References

| File | Read when |
|---|---|
| `references/nsys.md` | capturing or reading an Nsight Systems timeline |
| `references/ncu.md` | explaining one kernel with Nsight Compute; missing counter access |
| `references/torch-profiler.md` | attributing time to PyTorch operators |
| `references/launch-overhead.md` | many short kernels; CUDA graphs |
| `references/ml-workloads.md` | peaks and MFU, decode bandwidth, energy, distributed training, serving (**vLLM profiling**), `torch.compile`, memory |
