# Nsight Systems: where wall time goes

A timeline of CPU threads, CUDA API calls, kernels, copies and NVTX ranges. Use it to locate cost: GPU idle
time, launch gaps, synchronisations, copies, CPU work. Not for kernel internals (Nsight Compute) and not for
headline timings: tracing adds a cost to every launch, about 0.5 µs per kernel or more with software tracing.
Hardware tracing costs less; recent versions use it by default on Blackwell and later, and fall back to software on
MIG, vGPU, VMs and older GPUs. The report's Diagnostics Summary says which was used; `-t cuda-sw` forces software.

## Capture the steady state only

Mark the window in the program, after warmup:

```python
import torch
for i in range(total):
    if i == warmup:   torch.cuda.cudart().cudaProfilerStart()
    if i == warmup + n_profile: torch.cuda.synchronize(); torch.cuda.cudart().cudaProfilerStop()
    step()
```

```sh
nsys profile -t cuda,nvtx,osrt --capture-range=cudaProfilerApi --capture-range-end=stop \
     --cuda-graph-trace=node -o run --force-overwrite true -- python script.py
```

- `-t cuda,nvtx` is the minimum; add `osrt` for OS calls, `cudnn,cublas` for library ranges.
- Or use NVTX ranges as the window: `-c nvtx -p "step"` captures from the first range named `step`
  (set `NSYS_NVTX_PROFILER_REGISTER_ONLY=0` if the range name is a plain, unregistered string).
- `--pytorch=autograd-nvtx` adds NVTX ranges per PyTorch op (newer nsys), mapping kernels to ops.
- `--cudabacktrace=all --python-backtrace=cuda` attaches C and Python call stacks to CUDA API calls, to find
  which line launched a kernel or synchronised (availability varies by version: check `nsys profile --help`).
- `--cuda-graph-trace=node` shows each kernel inside a CUDA graph; the default (`graph`) shows the graph as one
  block, which hides what runs inside. Node tracing adds noticeable runtime overhead, so use it to see what
  runs, not to time graphed against eager: both runs are slowed, by different amounts. Per-kernel durations also
  shift a little between the two (the same ~1 µs kernel averaged 8% longer launched eagerly than inside a graph
  on an L4), so profile the mode that ships.
- `--gpu-metrics-devices=all` samples SM activity and memory bandwidth over time; it needs counter access
  (see `ncu.md`, Permissions). CUDA tracing itself does not. `nsys profile --gpu-metrics-devices=help` says
  whether the GPU can be sampled; "Already under profiling" means another tool (DCGM, another nsys) holds the
  counters, or the user lacks counter access.
- Features depend on the version (`nsys --version`): annotating `torch.compile` graphs, including their CUDA
  graphs, needs Nsight Systems 2026.2 or later; older versions show the kernels without ranges marking the compiled
  regions.
- Keep captures short (a few steps): reports grow fast.

## Read it

```sh
nsys stats -r cuda_gpu_kern_sum,cuda_api_sum,cuda_gpu_mem_time_sum,nvtx_sum --format csv run.nsys-rep
nsys analyze --force-export=true -r gpu_gaps,gpu_time_util,cuda_api_sync,cuda_memcpy_sync run.nsys-rep
nsys export -t sqlite run.nsys-rep      # for your own queries
```

| Look at | Tells you |
|---|---|
| GPU row: busy vs gaps | Idle GPU between kernels means overhead or host work, not slow kernels |
| `cuda_gpu_kern_sum` | Which kernels dominate GPU time and how many launches; percentages assume kernels ran one at a time |
| Kernel count per step × ~1–5 µs | Launch overhead budget; compare with the step time |
| `cudaLaunchKernel` average (in `cuda_api_sum`) above the average kernel time | The host can't launch as fast as the GPU runs: launch-bound |
| `cuda_api_sum`: `cudaStreamSynchronize`, `cudaDeviceSynchronize`, `cudaMemcpy` | Host blocking; often from `.item()`, `.cpu()`, printing or Python control flow on GPU values |
| Copies (`cuda_gpu_mem_time_sum`), pageable vs pinned | Transfers on the critical path; pageable host memory blocks |
| CPU thread during gaps (`osrt`, sampling) | Python, data loading, the dispatcher |
| NVTX ranges | Which step or op owns each cost |
| Streams side by side | Whether copies and compute overlap |

Multiple processes: one report per rank (`-o run_%q{RANK}`); compare ranks for stragglers.

## Traps

- `nsys analyze`'s `gpu_gaps` rule only reports idle periods over 500 ms by default: it finds stalls, not
  launch gaps. Use the API and kernel summaries for those. It also needs `--force-export=true` when an older
  `.sqlite` export sits next to the report.

- Only the process that calls `cudaProfilerStop` reliably flushes its data in capture-range mode.
- Kernel durations here are close to the real ones, but a set of short kernels is slowed by tracing; don't
  report a speedup of launch-bound code from nsys.
- `nsys` must match the driver well enough; an empty CUDA trace usually means a version mismatch or a
  container without the right capabilities.
