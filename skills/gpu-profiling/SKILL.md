---
name: gpu-profiling
description: Time and profile NVIDIA GPU work so the numbers mean what they're taken to mean. Separates timing (is it faster?) from profiling (why?), because profilers change what they measure. Covers steady-state capture (warmup, JIT and autotuning, clocks settling), hot versus cold caches, clock and power state, launch overhead and CUDA graphs, and reading Nsight Systems timelines, Nsight Compute kernel reports and torch.profiler traces; triages time into overhead, memory and compute, and judges efficiency against the right peak (MFU, decode bandwidth); and handles hosted and cloud GPUs (substituted models, no clock locking). Use when benchmarking a kernel, model step or serving path on a GPU, comparing two GPU implementations, running nsys, ncu or torch.profiler, reading .nsys-rep, .ncu-rep or Chrome traces, or when GPU numbers disagree between tools or runs. Includes `scripts/gpu_env.py` (GPU state snapshot) and `scripts/bench.py` (CUDA-event timer with clock sampling; interleaved A/B).
---

# GPU profiling

Get GPU numbers that can be trusted, and explanations that point at the real cause. Most GPU performance
mistakes come from one of three things:

- **Timing under a profiler.** Nsight Compute locks clocks, flushes caches and runs kernels one at a time;
  Nsight Systems adds about half a microsecond per kernel; torch.profiler's first steps carry tracing overhead.
  A speedup measured inside any of them may not exist outside.
- **Measuring the wrong state.** First calls include JIT compilation, autotuning, context creation and page
  mapping; clocks take seconds to settle; a kernel re-run on the same data finds it in L2. A number from the
  wrong state answers a different question.
- **Explaining from the wrong tool.** A kernel's metrics can't show that the GPU sits idle between kernels, and
  a timeline can't show why a kernel is slow.

## Rules

1. **Time without a profiler; profile to explain.** Timings come from CUDA events or a wall clock around the
   real code with no profiler attached. Profiler durations locate and explain; they never become the headline
   number. If a profiler shows a gain, re-time it without the profiler before reporting it.
2. **Measure steady state, and say what was excluded.** Warm up until JIT, autotuning and clocks have settled
   (seconds, not iterations, when clocks matter), then measure. In profilers, capture only the steady-state
   window (`references/nsys.md`, `references/ncu.md`, `references/torch-profiler.md`). If first-call cost
   matters to the claim (cold start, serving the first request), measure it separately and label it.
3. **State the cache state.** Hot (data left in L2 from the last call) and cold (L2 flushed or buffers rotated)
   are different claims; neither is wrong. A kernel benchmarked hot and used cold is overstated.
4. **Record the clocks.** SM clock, power and temperature during the timed run, and whether clocks were locked.
   A comparison where one arm ran at a lower clock (throttling, another process, a different card) compares
   clocks, not code. `scripts/bench.py` samples clocks per run; `scripts/gpu_env.py` snapshots the GPU.
5. **One GPU state for both arms.** Same card, driver, clocks policy, power limit and background load; nothing
   else running on the GPU (check before and after). Alternate or interleave A and B rather than running all of
   A then all of B: `bench.py a.py:setup b.py:setup` does it in one process, in ABBA blocks.
   A gain built from several steps is measured by timing the original against the final version in one A/B
   run, not by multiplying the step ratios; a winner picked from many attempts is confirmed with a fresh run.
6. **Check outputs, not only times.** A faster kernel that computes something else, or skips work for some
   inputs, isn't faster. Compare outputs against the reference before timing (`bench.py` does for two targets).
7. **Never invent a metric.** If a tool fails, returns nothing or lacks permission, say so and use another
   tool. Don't estimate a counter that wasn't collected.
8. **Report the setup with the number.** Tool and version, GPU and driver, clocks policy, hot or cold, warmup,
   iterations, what the timed region contains, and the raw per-iteration timings kept with the result.
   A timing you'll compare against later is kept as its `--json` file and cited by path; a remembered or
   summarised number is not a baseline.

## Workflow

1. **Question.** What is being claimed: a kernel's time, a step's time, throughput, latency at a batch size?
   Which region is timed, at which shapes and dtypes? Write it down before running anything.
2. **Environment.** `gpu_env.py` before the run: GPU, driver, clocks, power limit, other processes, whether
   counters are accessible. Stop if another process is using the GPU.
3. **Correctness.** Run once; compare outputs with the reference implementation.
4. **Time.** `bench.py` (or the project's own harness) with warmup, hot or cold stated, clocks sampled, per-
   iteration times written out. Repeat across processes if the claim is about runs, not iterations.
5. **Locate** with Nsight Systems or torch.profiler (steady-state window only). Where does wall time go: GPU
   busy or idle; which kernels dominate; copies, synchronisations, CPU work between launches?
6. **Triage** each dominant cost:

   | Sign | Regime | Next |
   |---|---|---|
   | GPU idle between kernels; many kernels under ~10 µs; CPU threads busy launching | Overhead | Count launches × ~1–5 µs; try CUDA graphs or fusion; `references/launch-overhead.md` |
   | Memory throughput near peak, compute low (ncu speed of light) | Memory-bound | Fewer bytes: fusion, layout, lower precision |
   | Compute throughput near peak | Compute-bound | Better instructions (tensor cores), less work |
   | Both low, GPU busy | Latency-bound | Occupancy, stalls, launch shape; `references/ncu.md` |
   | Gaps at synchronisations, copies, data loading | Host or pipeline | Overlap, pinned memory, async copies |

7. **Explain** the top kernels with Nsight Compute: speed of light first, then only the sections that bear on
   the regime. Profile a handful of launches, not the whole run.
8. **Efficiency.** Compare the achieved rate with the right peak: FLOP/s against the dense peak at the
   accumulate precision used, or bytes/s against memory bandwidth for memory-bound work; MFU for training,
   bytes per token for decode (`references/ml-workloads.md`).
9. **Re-time** any change suggested by steps 5–8 as in step 4, and compare against the baseline under the same
   GPU state.

## Pitfalls

| Pitfall | What goes wrong | Instead |
|---|---|---|
| Timing with `time.time()` and no synchronisation | Measures launch, not execution | CUDA events, or synchronise before reading a wall clock |
| Synchronising inside the timed loop | Adds a round trip per iteration | Record events per iteration; synchronise once at the end |
| ncu durations as timings | Locked clocks, flushed caches, serialised kernels | Time without a profiler; use ncu for metrics |
| nsys or torch.profiler for small-kernel speedups | Per-kernel tracing cost inflates launch-bound code | Wall clock or events with no profiler |
| Comparing ncu and nsys durations | Different methods; differ legitimately | If they differ by more than ~2×, check clock, cache and replay settings |
| Percentages from `nsys stats` kernel summaries | Computed as if kernels ran one after another | Use the timeline when streams overlap |
| A few iterations after one warmup call | Clocks still ramping; autotuning not done | Warm up by time (≥1–3 s) and check clocks settled |
| Same input every iteration | L2 holds it; memory-bound kernels look faster | Rotate buffers or flush L2 for cold numbers |
| Inputs smaller than L2 (40 MB on A100, 50 MB on H100; check the card) | Even "memory-bound" timings read from cache | Flush with a buffer well over the L2 size, or size inputs well beyond it |
| Events on one stream, work on others | The end event fires before side-stream work finishes, so the time is too short | Make the timed stream wait on every stream the code uses, or synchronise the device |
| First calls timed, or cold start blamed on the kernel | Since CUDA 12.3 modules load on first call; builds without native code for the GPU compile PTX at first launch | Warm up; check `torch.cuda.get_arch_list()` for `sm_XY`, not just `compute_XY` |
| Float32 baselines of unknown precision | TF32 matmul is off by default in PyTorch, on in NGC containers; it can flip a speedup | State and fix `torch.backends.cuda.matmul.allow_tf32` (or `set_float32_matmul_precision`) for both arms |
| CUDA graphs judged from a profiler | Profiler adds launch overhead | Time graph and no-graph with a wall clock |
| Tool defaults assumed | Defaults change between versions (ncu clock control, do_bench return mode) | Check `--help` or docs for the installed version |
| `nvidia-smi` utilisation read as "GPU busy" | It's the share of time any kernel ran, however small | Timeline gaps and kernel sizes; speed of light per kernel |
| Efficiency against a spec-sheet peak | Sheets quote sparse or FP16-accumulate peaks (GeForce FP32 accumulate runs at half rate) | Dense peak at the accumulate precision used |
| `torch.compile` timed from the first calls, or recompiling inside the loop | Compilation lands in the timing | Warm up; `TORCH_LOGS=recompiles` |
| Idle gaps between timed runs, or A always run before B | Clocks drop to idle states within seconds; order effects of tens of percent are common | Time back to back after warmup; interleave or randomise arm order |
| `ERR_NVGPUCTRPERM` treated as a dead end | Counters need admin or `CAP_SYS_ADMIN`; often blocked in containers | nsys CUDA tracing and torch.profiler work without counters |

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
  also be blocked (`gpu_env.py` says which); then fall back to nsys CUDA tracing or torch.profiler.
- **Containers see only their own processes.** An empty process list from `nvidia-smi` doesn't prove the GPU
  is free.
- **Container files disappear when the job ends.** Write traces, reports and raw timings to persistent storage.

## Reporting

One line per number, plus the setup:

> step time 18.4 ms (median of 200, p10–p90 18.1–18.9), hot L2, warmup 3 s, SM clock 1965–1980 MHz, H100 SXM
> (GPU-3f2a…), driver 570.xx, CUDA 12.8, torch 2.x, timed region: forward + backward, batch 8 × 2048, bf16.
> Raw: `run-17/times.csv`.

Name the backend that actually ran (attention, GEMM, MoE or quantisation kernels), from the framework's startup
log or the kernel names in a trace: frameworks fall back to other kernels silently when a GPU lacks a fast path
(common on new architectures), and a result is only comparable with one that ran the same backend.

Comparisons give both absolute numbers and the ratio with its interval, both arms' clocks, and the interleaving
used. A ratio whose interval includes 1 is "no clear difference", whatever its point value. Explanations
name the tool, its version and settings (`ncu --set ... --clock-control ...`), and the kernels and launches
profiled.

## Scripts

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

## Checklist

- [ ] Claim and timed region written down; shapes, dtypes and batch named
- [ ] GPU free of other work; environment (GPU model and UUID) recorded before and after
- [ ] Outputs checked against a reference
- [ ] Timings from events or wall clock with no profiler attached
- [ ] Warmup by time; clocks settled; hot or cold stated
- [ ] Both arms under the same GPU state, interleaved
- [ ] Profilers used only on the steady-state window, with their settings recorded
- [ ] No metric reported that a tool didn't produce
- [ ] Raw per-iteration timings kept with the result
