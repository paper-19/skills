# ML workloads: efficiency, training, inference, compilation, memory

## Efficiency against the right peak

Achieved rate ÷ peak rate says how much is left. The peak has to match the work:

- **Dense, not sparse.** Spec sheets often quote 2:4 structured-sparsity peaks, double the dense figure.
  Example: an H100 SXM bf16 matmul at 700 TFLOPS is 71% of the 989 TFLOPS dense peak, but looks like 35%
  against the 1979 TFLOPS sparse figure.
- **The accumulate precision used.** On GeForce cards, 16-bit tensor math with FP32 accumulation (always the
  case for BF16) runs at half the FP16-accumulate rate the spec sheet leads with.
- **The clock it ran at.** Peaks assume boost clocks; a power- or thermally-limited run can't reach them.
- **Memory-bound work** is judged in bytes per second against memory bandwidth, not FLOPs.

Count FLOPs with `torch.utils.flop_counter.FlopCounterMode` (per-op formulas; register custom ops), and time
separately without a profiler. `torch.profiler(with_flops=True)` estimates only matmul and convolution and
reports 0 for other ops.

**Training: MFU.** Model FLOPs utilisation = tokens/s × FLOPs per token ÷ peak FLOP/s. For a dense transformer
FLOPs per token ≈ 6N (2N forward, 4N backward; N = parameters), plus about 12·L·H·Q·T for attention (PaLM,
arXiv 2204.02311). MFU excludes recomputation; hardware FLOPs utilisation (HFU) includes it. Say which.

**Inference: bytes, not FLOPs, for decode.** Prefill is mostly compute-bound. Decode at small batch is a
matrix-vector product (about 1 FLOP per byte of weights), so it's memory-bound: a ceiling on decode steps per
second is bandwidth ÷ (weight bytes + batch × KV-cache bytes per sequence). Compare measured tokens/s with that
ceiling; batching raises FLOPs per byte for the linear layers but not for attention.

## Utilisation numbers that mislead

`nvidia-smi` "GPU utilisation" is the share of time at least one kernel was running. It reads 100% with one
tiny kernel at a time and idle tensor cores. Better views: the timeline (gaps, kernel sizes), Nsight Compute
speed of light per kernel, or on datacenter GPUs DCGM profiling fields (`SM_ACTIVE`, `SM_OCCUPANCY`,
`PIPE_TENSOR_ACTIVE`, `DRAM_ACTIVE`), which need counter access and can conflict with a running profiler.

## Energy

- Difference NVML's energy counter (`nvmlDeviceGetTotalEnergyConsumption`, millijoules, whole GPU, Volta and
  later) across the timed window. It updates about every 100 ms, so use windows of a second or more.
- Don't integrate sampled watts: NVML's power reading is a 1 s average on Ampere (except GA100) and later, and
  `nvidia-smi` sampling covered only about a quarter of runtime on A100 and H100 (arXiv 2312.02741).
- Report joules per token, per step or per request, with the power limit. The counter covers the whole GPU,
  so idle gaps and other processes count too.

## Distributed training

- One trace per rank (`torch.profiler` per process, or `nsys -o run_%q{RANK}`); compare ranks for stragglers.
- Holistic Trace Analysis (`HolisticTraceAnalysis`, on torch.profiler traces) breaks GPU time into compute,
  communication, memory and idle per rank; splits idle time into host wait and kernel wait; and reports
  communication-computation overlap (compute time during communication ÷ communication time).
- Nsight Systems recipes on per-rank reports: `nsys recipe nccl_gpu_overlap_trace --input <dir>` (overlap per
  kernel) and `nccl_gpu_time_util_map` (heatmap). NCCL is seen through NVTX, so capture with `-t cuda,nvtx`;
  older versions lack these recipes (`nsys recipe --help`).
- Collective bandwidth: `nccl-tests` (`all_reduce_perf -b 8 -e 1G -f 2`) reports `algbw` and `busbw`;
  `busbw` = `algbw` × 2(n−1)/n for all-reduce, comparable with link bandwidth across rank counts.

## Serving

- Time requests end to end (time to first token, time per output token, throughput at a stated concurrency),
  then profile a few requests only: serving traces grow fast and flushing them is slow.
- vLLM: start the server with `--profiler-config '{"profiler": "torch", "torch_profiler_dir": "..."}'` (0.13 and
  later; the older `VLLM_TORCH_PROFILER_DIR` variable was removed in 0.16), then profile a few requests
  (`vllm bench serve --profile`), or run the server under `nsys` with a capture range.
- llama.cpp: `llama-bench` for prompt and generation throughput at fixed settings; profile the server under
  `nsys` like any CUDA program.

## torch.compile

- Compilation happens on the first calls and on every recompile: warm up, and watch for recompiles inside the
  timed region with `TORCH_LOGS=recompiles` (and `graph_breaks` for where graphs split).
- In torch.profiler traces, compiled code appears as "Torch-Compiled Region" events; several nested ones mean
  graph breaks. `TORCHINDUCTOR_UNIQUE_KERNEL_NAMES=1` gives Inductor's Triton kernels names that say what they
  fuse (`triton_poi_fused_...`).
- `mode="reduce-overhead"` adds CUDA graphs; time it against `mode="default"` without a profiler.

## Memory

- `torch.cuda.memory._record_memory_history()`, run, `torch.cuda.memory._dump_snapshot("snap.pickle")`, then
  open it at pytorch.org/memory_viz: allocations over time with their stack traces.
- Reserved much larger than allocated at an out-of-memory error suggests fragmentation.
- `torch.cuda.max_memory_allocated()` after `reset_peak_memory_stats()` gives the peak of a step.

## Hidden synchronisation

- `torch.cuda.set_sync_debug_mode("warn")` prints a stack trace at each synchronising call (`.item()`, boolean
  mask indexing, `nonzero`, indexing with a Python list, `torch.tensor(..., device="cuda")` from host data).
  It misses syncs made directly by extensions and some namespaces.
- `copy_(non_blocking=True)` from pageable memory doesn't overlap with anything; only pinned memory does.

## Run-to-run variation in ML code

- `torch.backends.cudnn.benchmark=True` and library autotuning time candidate algorithms on the first calls and
  can pick different ones in different runs: warm up, and compare across processes, not just iterations.
- Deterministic settings (`torch.use_deterministic_algorithms(True)`, `cudnn.benchmark=False`) change which
  kernels run, so time the configuration you will actually use.
