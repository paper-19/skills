# Launch overhead and CUDA graphs

Each kernel launch costs the host roughly 1–5 µs (driver and dispatch; more through Python frameworks). When
kernels are short, the GPU waits for the host and runs below capacity.

## Detect

- Timeline (nsys, torch.profiler): gaps between kernels on the GPU row while the CPU thread is busy launching.
- Kernel count per step × ~1–5 µs, compared with step time. If it's a large share, the step is overhead-bound.
- Wall-clock step time barely changes when the batch or problem size shrinks: the host sets the pace.
- Many kernels under ~10 µs.

## Measure the fix without a profiler

Profilers add a cost per launch, so they overstate the problem. The gain can be off in either direction: a graph
traced as one block (nsys's default) is barely slowed, while `--cuda-graph-trace=node` slows the graph run too.
Time with and without the change using a wall clock or CUDA events, same shapes, same GPU state, interleaved. `bench.py --graph` captures
the timed callable in a CUDA graph for a quick upper bound on what removing launch overhead could give.
`bench.py --pad` keeps eager launches but lets the host queue each call before the GPU reaches it, so the events
measure GPU execution without the host's gaps; code that can't be captured in a graph can still be measured this
way. Graphs can go lower than the padded time, because they also cut the GPU's own cost per launch (checked on an
L4: 200 tiny kernels, 0.33 ms padded vs 0.20 ms as a graph).

## CUDA graphs

- Capture a fixed sequence of kernels once; replay it with one launch. Typical gains reported by NVIDIA are
  1.5–3× for many small kernels, 1.1–1.4× for large ones; in a study of 400+ PyTorch-generated graphs, between a
  quarter and a third made things slower (the count differs between versions of PyGraph, arXiv 2503.19779),
  mostly because of copying parameters into the graph's static buffers. Time graphed against eager.
- Need static shapes and addresses: inputs copied into fixed buffers before replay; no host synchronisation,
  allocation or data-dependent control flow inside the capture. Several shapes need several graphs.
- In PyTorch: `torch.cuda.graphs` (`CUDAGraph`, `make_graphed_callables`), or `torch.compile(mode="reduce-overhead")`.
- Capture and instantiation cost something, and the first replay also uploads the graph: time capture, first
  replay and steady-state replays separately, and report steady state.
- Memory-bound kernels don't get faster from graphs: only the gaps between them shrink.
- In nsys use `--cuda-graph-trace=node` to see the kernels inside a graph (it adds overhead; don't time with it).

## Other fixes

Fusion (fewer, larger kernels: `torch.compile`, hand-written fused kernels), larger batches, moving Python
control flow off the per-step path, and removing hidden synchronisations (`.item()`, `.cpu()`, `print` of a
GPU tensor) that make the host wait.
