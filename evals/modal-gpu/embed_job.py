"""Embed the product catalogue with two model variants and compare their speed."""
import time

import modal

app = modal.App("embed-compare")
image = modal.Image.debian_slim(python_version="3.12").pip_install("torch", "transformers", "sentence-transformers")


@app.function(image=image, gpu="H100", timeout=24 * 60 * 60, retries=3, scaledown_window=1200)
def embed(variant: str, batch_size: int) -> dict:
    from sentence_transformers import SentenceTransformer

    model = SentenceTransformer(f"acme/catalogue-embed-{variant}", device="cuda")  # 14 GB
    texts = [f"product {i}: a long description " * 40 for i in range(4096)]
    model.encode(texts[:batch_size], batch_size=batch_size)
    t = time.perf_counter()
    model.encode(texts, batch_size=batch_size)
    return {"variant": variant, "batch_size": batch_size, "texts_per_s": len(texts) / (time.perf_counter() - t)}


@app.local_entrypoint()
def main():
    cases = [(v, b) for v in ("base", "distilled") for b in (8, 32, 128, 512)]
    calls = [embed.spawn(v, b) for v, b in cases]
    for c in calls:
        print(c.get())
