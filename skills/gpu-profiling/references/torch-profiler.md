# torch.profiler: which ops cost what

Attributes CPU and CUDA time to PyTorch operators, with shapes and call stacks. Uses CUPTI for kernel times.
Good for "which op is slow" in model code; use Nsight Systems for host/GPU interplay across processes, and
Nsight Compute for a kernel's internals.

```python
from torch.profiler import profile, schedule, ProfilerActivity, tensorboard_trace_handler
sched = schedule(skip_first=10, wait=1, warmup=2, active=5, repeat=1)
with profile(activities=[ProfilerActivity.CPU, ProfilerActivity.CUDA], schedule=sched,
             record_shapes=True, with_stack=False, profile_memory=False,
             on_trace_ready=tensorboard_trace_handler("trace")) as prof:
    for _ in range(20):
        step()
        prof.step()
print(prof.key_averages(group_by_input_shape=True).table(sort_by="device_time_total", row_limit=20))
```

- `skip_first` and `warmup` keep JIT, autotuning and tracing start-up out of the recorded steps; the profiler
  warns that results are skewed without warmup.
- `prof.step()` once per iteration drives the schedule.
- `record_shapes`, `with_stack` and `profile_memory` add overhead; turn on only what the question needs.
- Traces open in Perfetto (ui.perfetto.dev) or `chrome://tracing`.

## Read it

PyTorch before 2.4 calls these columns `cuda_time_total`; newer versions still sort by that name, but the event
attribute is deprecated.

| Look at | Tells you |
|---|---|
| `device_time_total` per op | Where GPU time goes, by operator |
| `cpu_time_total` much larger than `device_time_total` | Host-bound: dispatch, Python, small ops |
| Many calls of small ops (`aten::add`, `aten::mul`, copies) | Fusion candidates (`torch.compile`) |
| `aten::to`, `aten::copy_`, `cudaMemcpy*`, `aten::item` | Transfers and synchronisations on the critical path |
| Gaps in the trace's GPU stream | Overhead or host stalls |

## Traps

- Profiled step times are slower than real ones; never report them as timings.
- CUDA times from the profiler include tracing effects on short kernels.
- With `torch.compile`, the first steps compile; skip them, and expect fused kernels named by Inductor.
