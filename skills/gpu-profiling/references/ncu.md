# Nsight Compute: why a kernel is slow

Per-kernel hardware metrics. Use it on the few kernels that dominate, after a timeline has shown which ones.
Not for timings: by default it locks clocks, flushes caches before each replay and runs kernels one at a time.

## Pick the launches

```sh
ncu --profile-from-start off --kernel-name regex:"gemm|attn" --launch-skip 5 --launch-count 3 \
    --section SpeedOfLight -o k -- python script.py
ncu --import k.ncu-rep --page details --csv
```

- `--profile-from-start off` with `cudaProfilerStart/Stop` in the program skips warmup, JIT and autotuning.
- First run without `--kernel-name` (or with nsys) to learn the real kernel names.
- Start with `--section SpeedOfLight`; add sections for the regime it shows. `--set full` is slow and large:
  use it on one or two launches only.
- Build with `-lineinfo` (nvcc) to map metrics to source lines (`--section SourceCounters`, `--page source`).

## Read it

| Section | Question |
|---|---|
| `SpeedOfLight` | Memory and compute throughput as % of peak: which is the limit? Both low: latency-bound |
| `MemoryWorkloadAnalysis` | Which level (DRAM, L2, L1, shared) carries the traffic; hit rates; uncoalesced access |
| `ComputeWorkloadAnalysis` | Which pipes are busy; tensor cores used or not |
| `Occupancy`, `LaunchStats` | Achieved vs theoretical occupancy; what limits it (registers, shared memory, block size) |
| `WarpStateStats` | Why warps stall (memory dependency, barrier, not selected) |
| `SourceCounters` | Which lines cause the stalls or uncoalesced accesses |
| `InstructionStats` | Instruction mix; whether the expected instructions appear |

Roofline view: arithmetic intensity (FLOPs per byte) against the ridge point tells memory- from compute-bound
independent of the current implementation.

Rough thresholds from NVIDIA's Compute Triage Guide, checked in this order: waves per SM
(`launch__waves_per_multiprocessor`) below 1 means the grid never fills the GPU; SM and memory throughput
(`sm__throughput`, `gpu__compute_memory_throughput`, % of peak) below about 60% is latency-limited, above about
80% is near a limit; scheduler issue rate (`smsp__issue_active.avg.per_cycle_active`) below 0.5 means warps
can't issue, and stall reasons say why. Judge a change by kernel duration, not by these percentages: they can
fall while the kernel gets faster.

## Settings that change the numbers

| Setting | Default | Effect |
|---|---|---|
| `--clock-control` | `base` before Nsight Compute 2026.1; `boost` from 2026.1 | Locks clocks; `none` lets them float like a real run |
| `--cache-control` | `all` | Flushes caches before each replay (cold); `none` keeps them warm |
| `--replay-mode` | `kernel` | Replays each kernel in isolation; `application` or `range` keep surrounding behaviour |

Where clocks can't be locked (containers and most hosted GPUs), the default fails with "Failed to lock GPU
clock frequencies": run with `--clock-control none`; clocks then float, so record the SM frequency ncu reports
and compare kernels at similar clocks. For isolated kernel analysis the defaults are otherwise right. For behaviour as in the real system use
`--replay-mode range` (or `application`) with `--clock-control none --cache-control none`. If ncu and nsys
durations differ by more than about 2×, check these first. Record the settings with every result; check
`ncu --help` for the installed version's defaults.

## Permissions

`ncu --list-chips` lists the chips the installed version can profile; a GPU newer than the installed ncu
can't be profiled.

ncu needs GPU performance counters (`ERR_NVGPUCTRPERM` without them). On Linux they're limited to admin users
unless the host's driver allows everyone (`grep RmProfilingAdminOnly /proc/driver/nvidia/params`: 1 = admin
only; `gpu_env.py` reports it). Opening them takes a change on the host (driver option
`NVreg_RestrictProfilingToAdminUsers=0`) or a container started with `--cap-add=SYS_ADMIN`; root inside a container
isn't enough, and hosted containers usually can't get either. A monitoring service (DCGM) can also hold the counters. Without counters, nsys CUDA tracing and
torch.profiler still work: report that kernel metrics weren't available rather than estimating them.
