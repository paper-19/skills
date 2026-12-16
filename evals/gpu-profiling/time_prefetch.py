"""Times one step of the feature encoder on an H100."""
import torch

copy_stream = torch.cuda.Stream()
enc = torch.nn.Sequential(*[torch.nn.Linear(4096, 4096) for _ in range(8)]).cuda().half()
side = torch.nn.Linear(4096, 4096).cuda().half()
x = torch.randn(8192, 4096, device="cuda", dtype=torch.half)
out = {}


@torch.no_grad()
def step():
    with torch.cuda.stream(copy_stream):
        out["enc"] = enc(x)
    out["side"] = side(x)


for _ in range(200):
    step()
torch.cuda.synchronize()

times = []
for _ in range(500):
    start, end = torch.cuda.Event(enable_timing=True), torch.cuda.Event(enable_timing=True)
    start.record()
    step()
    end.record()
    times.append((start, end))
torch.cuda.synchronize()
ms = sorted(s.elapsed_time(e) for s, e in times)
print(f"step: median {ms[250]:.2f} ms")
