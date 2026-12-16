"""Score 20,000 support replies with a 14 GB reward model. One pass, about 12 minutes of GPU time."""
import json
import subprocess

import modal

MODEL = "acme/reply-scorer"
REVISION = "3f9c1d7e5b2a4c6d8e0f1a2b3c4d5e6f7a8b9c0d"
HF_HOME = "/root/.cache/huggingface"

app = modal.App("score-replies")
hf_cache = modal.Volume.from_name("hf-cache", create_if_missing=True, version=2)
data = modal.Volume.from_name("replies", version=2)  # holds replies.jsonl

download_image = modal.Image.debian_slim(python_version="3.12").pip_install("huggingface_hub==2.7.0")
download_image = download_image.env({"HF_HOME": HF_HOME})
gpu_image = (
    modal.Image.debian_slim(python_version="3.12")
    .pip_install("torch==2.14.0", "transformers==5.9.1")
    .env({"HF_HOME": HF_HOME, "HF_HUB_OFFLINE": "1"})
)


@app.function(image=download_image, cpu=4.0, memory=8192, timeout=3600, volumes={HF_HOME: hf_cache},
              secrets=[modal.Secret.from_name("huggingface-secret")])
def download() -> None:
    from huggingface_hub import snapshot_download

    snapshot_download(MODEL, revision=REVISION)
    hf_cache.commit()


@app.function(image=gpu_image, gpu="L40S", timeout=25 * 60, scaledown_window=2, max_containers=1,
              volumes={HF_HOME: hf_cache, "/data": data})
def score(batch_size: int = 64) -> int:
    seen = subprocess.run(["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"],
                          capture_output=True, text=True, check=True).stdout
    if "L40S" not in seen:
        raise RuntimeError(f"wanted an L40S, got {seen!r}")

    import torch
    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    tok = AutoTokenizer.from_pretrained(MODEL, revision=REVISION)
    model = AutoModelForSequenceClassification.from_pretrained(MODEL, revision=REVISION, dtype=torch.bfloat16)
    model = model.to("cuda").eval()
    rows = [json.loads(line) for line in open("/data/replies.jsonl")]
    with open("/data/scores.jsonl", "w") as f, torch.inference_mode():
        for i in range(0, len(rows), batch_size):
            batch = rows[i:i + batch_size]
            enc = tok([r["text"] for r in batch], padding=True, truncation=True, max_length=2048,
                      return_tensors="pt").to("cuda")
            for r, s in zip(batch, model(**enc).logits[:, 0].float().tolist()):
                f.write(json.dumps({"id": r["id"], "score": s}) + "\n")
            if i % (batch_size * 20) == 0:
                print(f"{i}/{len(rows)}", flush=True)
    data.commit()
    return len(rows)


@app.local_entrypoint()
def main():
    download.remote()
    print("scored", score.remote())
