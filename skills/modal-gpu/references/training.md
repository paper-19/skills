# Training and other long runs on Modal

Mechanics of runs that last tens of minutes to hours: fine-tuning, training, long evaluations. What to train,
on what data, with which hyperparameters, belongs to the project, not here. Marked **tested** where a run on
Modal (modal 1.7.0, December 2026) backs it; the rest is from the docs.

## Contents

1. A long run will be interrupted: resume, don't restart
2. Checkpoints
3. Launching and collecting long runs
4. Multi-GPU and multi-node
5. Data
6. Watching a long run

## 1. A long run will be interrupted: resume, don't restart

Three things restart a GPU function on the **same input**, in a fresh container:

- **Preemption.** GPU work is preemptible; Modal restarts the input elsewhere.
- **A crash.** A process that exits on its own counts as a crashed container, and Modal reruns the input even
  with no `retries=` (8 times in testing, `operations.md` §2).
- **`retries=`**, on an exception.

So the function must find its own progress and continue. **Tested** on a T4: a training loop that checkpointed
every 50 steps, crashed itself at step 150 (`os._exit(3)`) and set no `retries=`; Modal reran it, the second
attempt loaded the step-150 checkpoint and finished all 300 steps.

The rules that made it work:

- **The run id is an input, not computed inside.** Pass it from the caller (`train.remote(run_id)`): a rerun
  gets the same input, so the same id, so the same checkpoint folder. An id made inside the function (time,
  uuid) would start over on every attempt.
- **Load the latest checkpoint first, if there is one**, then loop from its step.
- **Count attempts** (append a line to a file on the Volume at start, `commit()`): you'll want to know a run
  was restarted, and the ledger writes one record per attempt (the interrupted one stays `running`, and
  `spend` lists it as started but never finished).
- **`timeout=` applies per attempt.** Size it for one attempt plus the reload, not the whole job.

## 2. Checkpoints

- **To a Volume, atomically, then `commit()`.** Save to `latest.pt.tmp`, `os.replace` it onto `latest.pt`
  (a crash mid-save leaves the previous good one), then `volume.commit()` so a new container sees it.
  Without the commit, a rerun in another container may not see the file.
- **One folder per run id**: `/ckpt/<run_id>/`. Keep the last one or two; delete older ones as you go
  (storage beyond 1 TiB bills).
- **Save everything needed to continue**: model, optimizer, scheduler, step, data position and RNG state. A
  model-only checkpoint resumes with a different optimizer state and a different result.
- **How often**: often enough that a lost interval costs less than the saving does. With preemption likely
  every few hours, every 10–30 minutes of GPU time is typical; measure save time with a ledger phase
  (`rec.phase("checkpoint")`) and keep it a small share.

## 3. Launching and collecting long runs

- **`modal run --detach train.py`**: the run continues when your terminal or laptop disconnects. Without
  `--detach`, closing the session stops the app.
- **Or `spawn` and come back:** `call = train.spawn(run_id)`, print `call.object_id`; later
  `modal.FunctionCall.from_id(id).get(timeout=0)` (results are kept 7 days).
- **`timeout=`** is per attempt, up to 24 hours. For longer jobs, checkpoint and let the next attempt (or a
  new call with the same run id) continue.
- **Budget:** a long run's worst case is its timeout × attempts. Run it through the template's budget check
  (`check_budget`) or `cost` first.

## 4. Multi-GPU and multi-node

- **One container, several GPUs:** `gpu="H100:8"`. Start workers with `torchrun` from inside the function (a
  subprocess: `torchrun --nproc-per-node 8 train.py ...`), or use a framework launcher. Billing is N× and
  capacity waits are longer; each GPU counts against the workspace GPU limit (`operations.md` §1).
- **Several containers (multi-node):** `@modal.clustered(size=N, rdma=True)` on the function (the
  `modal.experimental.clustered` form is deprecated in 1.7); `modal.experimental.get_cluster_info()` inside
  gives the rank and peer addresses for `torch.distributed`. Availability depends on GPU type and plan. **Not
  tested here.**
- Prove the training loop on one GPU first, then on one multi-GPU container, then across nodes: each step
  adds failure modes that are expensive to debug at the next size.

## 5. Data

- Datasets on a Volume, filled by a CPU function (as with weights, `cost.md` §1). Read-mostly data on a
  Volume is fine; many small files load slowly, so pack them (tar, parquet, webdataset shards).
- Volumes are last-write-wins per file: each worker writes its own files.
- After another container writes, `volume.reload()` to see it.

## 6. Watching a long run

- `ledger.run(..., stall_s=...)` with `rec.beat(step=step, loss=...)` every step or every few: a stalled run
  stops in `stall_s` instead of billing to the timeout, and the last progress is in the record.
- Phases per activity (`data`, `train`, `eval`, `checkpoint`) show where the hours went (`spend --phases`).
- `modal_lookup.py running --probe` while it runs: utilization near 0 for minutes on a training job usually
  means a data-loading or synchronisation stall (`operations.md` §3).
