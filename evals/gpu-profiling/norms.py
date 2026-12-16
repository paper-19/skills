"""Two RMSNorm implementations with the same interface. x: (batch, seq, dim), weight: (dim,)."""
import torch


def rmsnorm_base(x, weight, eps=1e-6):
    h = x.float()
    h = h * torch.rsqrt(h.pow(2).mean(-1, keepdim=True) + eps)
    return (h * weight.float()).to(x.dtype)


@torch.compile
def rmsnorm_fused(x, weight, eps=1e-6):
    h = x.float()
    scale = torch.linalg.vector_norm(h, dim=-1, keepdim=True).reciprocal() * x.shape[-1] ** 0.5
    return (h * (scale * weight.float())).to(x.dtype)
