---
name: modal-gpu
description: Run GPU jobs on Modal (modal.com) from Python, cheaply, LLM inference and profiling, kernel benchmarks, fine-tuning and training. Covers the modal 1.7 client and CLI, choosing a GPU by cost per unit of work and pinning it, CUDA images, Volumes for weights and results, keeping downloads and startup off the GPU, one container per sweep, debug vs measurement GPUs, cost ledgers with provenance, workspace budgets (modal-gpu.json), hung jobs and the watchdog, idle billing, the workspace GPU limit, iterating against a warm Sandbox, and resuming long runs from checkpoints. Use it whenever you write, run or review code on Modal, pick a GPU, estimate or explain Modal costs, check on a running or stuck job, decide how many long requests or conversations to run at once against one inference server, or decide whether a job needs Modal at all or fits a GPU the workspace already has. Includes price lookup, GPU picker, cost, budget and spend checks, job probe, app checker, ledger and job template.
---

# Modal GPU jobs

Modal runs Python functions in containers on its GPUs, billed per second from container start to exit. A job is an
`App` with functions; each names an image, a GPU and the Volumes and Secrets it mounts. `modal run file.py` builds
the image, starts the containers and streams logs back. For short, repeated experiments most of the bill is GPU
time spent **not measuring**: downloads, startup, idling, hangs.

Docs: https://modal.com/docs/guide, https://modal.com/docs/reference, https://modal.com/docs/examples,
https://modal.com/pricing.

**Source of truth, in order:** (0) the workspace's own settings and instructions: `modal-gpu.json` (GPU limit,
budget, ask-first threshold, the workspace's own GPUs; `modal_lookup.py budget` shows them) and the project's agent
instructions; (1) the installed client: `modal --version`, `modal <cmd> --help`, `modal_lookup.py version`;
(2) the docs site; (3) this skill (modal 1.7.0, December 2026). Modal
changes fast, so check an API against the installed client before using it. **Prices are never hardcoded**:
`modal_lookup.py prices` reads them live (`modal billing rates --json`, cached a day), or from a rates file you
fill from the pricing page if that fails; without rates the tools say a price is unknown.

## Where to run: maybe not on Modal

Decide this first. The workspace may already have GPUs (`own_gpus` in `modal-gpu.json`): this machine, a server
on the network, a lab workstation, a shared cluster. Each entry's `access` says how to reach it (`ssh host`,
`this machine`, a scheduler command); no `access` means not reachable yet. **Use an own GPU when it fits**: enough
memory, the precision or architecture the job needs, one GPU, reachable now, its `notes` allow it, and the
result needn't come from a particular cloud GPU type. Trying things out and debugging belong there: it costs
nothing per second. **Use Modal** when nothing owned fits, or for a specific GPU type, more GPUs, parallel
fan-out, or to keep the own GPU free. `pick` lists own GPUs first and says which fit and can be reached. An own
GPU may be busy (a service, another user): check free memory (`nvidia-smi`) and its `notes` before running, and
don't stop what holds it without asking.

On an own GPU the generic practice still applies: pinned packages, provenance, the ledger (it writes `./ledger`
off Modal; `spend` and `value` count those runs at $0), watchdog limits, checking results. The template runs
there with `python job.py` (no image, Volumes or budget). Images, Volumes, billing, the GPU limit and the budget
are Modal's alone.

## Rules (every time)

**Correctness**

1. **Pick the GPU by memory, then precision, then cost per unit of work** (`pick`, then rule 10). FP4 needs
   Blackwell (B200, B300, RTX-PRO-6000); FP8 needs Ada, Hopper or Blackwell.
2. **Pin the GPU when the number matters.** `H100` may run on an H200, `A100` on an 80 GB card, `B200+` on a
   B300: measure on `H100!`, `A100-80GB`, `B200`.
3. **Pin every package and the base image**, and order image layers stable first: base, apt, pip, env, then
   `add_local_*` (added at start, so nothing can follow them unless `copy=True`).
4. **Secrets through `modal.Secret`, results through Volumes**, one file per run, `commit()`ed.

**Cost** (`references/cost.md`)

5. **No GPU time for non-GPU work.** Weights on a Volume filled by a CPU function; precompiled kernels installed
   at image build (on `gpu="T4"` if the step needs to see a GPU); cache Volumes checked to fill; never a Volume on
   a path the image already fills. Read the startup log: some startup can't be cached (`cost.md` §1).
6. **One container per sweep.** Build each setup once and run every case on it (`cost.md` §2).
7. **Debug cheap, smoke the target, measure pinned.** An own GPU with the same precision is the cheapest debug
   card; otherwise the cheapest Modal card. The cheap card catches plumbing bugs but may run other kernels, so
   run `--mode target-smoke` on the pinned GPU before a long measurement. Never carry timings across cards or
   hosts: eager-mode latency tracks the host CPU (`cost.md` §3).
8. **Nothing bills idle by accident.** No `min_containers`/`buffer_containers` on GPU functions for experiments;
   `scaledown_window` 60 s or less; `modal app stop` served apps (`cost.md` §6). Warm on purpose is fine when
   the gap between iterations is shorter than a cold start: start the server once in a GPU Sandbox, exec your
   code against it, terminate it when done (`cost.md` §8).
9. **Estimate before, record after, stay in budget.** `prices`, then `cost` or the template's worst case,
   checked against the workspace budget: over what's left, refused; over `ask_above_usd`, ask the user, then
   `--confirm-spend`. Every run writes a ledger record with its provenance; `spend --phases` after a session
   (`cost.md` §4, §6).
10. **Choose the GPU by cost per unit of work, not per hour.** A faster card at twice the price can be cheaper
    per result, and startup favours cheap cards for small jobs. For anything bigger than a few dollars, run
    `--mode compare` on the candidates at the real operating point, then `value --work N` (`cost.md` §9).

**Running** (`references/operations.md`)

11. **Fail fast, stop hangs early.** `ledger.expect_gpu(...)` first; `timeout=` about twice the expected runtime;
    watchdog limits (`max_s=`, `stall_s=` + `rec.beat()`); no `retries=` while developing. Never end a hang by
    exiting the process: Modal reruns it up to 8 times (`operations.md` §2).
12. **Know the GPU limit, and don't hog it.** It counts GPUs across the workspace, can be below the published
    10, queues the excess with no fair sharing, and idle warm containers keep their slots. Measure it once
    (`assets/concurrency_probe.py`), record it as `gpu_limit`, cap fan-out with `max_containers=`
    (`operations.md` §1).
    Within one server, long requests share the GPU's cache: at most cache tokens ÷ longest request at once, and a
    falling cache hit rate means too many (`operations.md` §4).
13. **Hung or slow? Look before stopping** (`running --probe`, logs, `py-spy`; `operations.md` §3).
14. **Long runs resume, not restart.** Preemption, crashes and retries rerun the same input in a new container:
    pass the run id in, checkpoint atomically to a Volume and `commit()`, load the latest checkpoint first,
    size `timeout=` per attempt, launch with `--detach` (`training.md`).

**Checking**

15. **Look before you claim it's done.** `check app.py` before the first run; after it, logs read, GPU confirmed,
    outputs fetched, ledger record read. Say what ran, on which GPU and host, for how long, and what it cost.
    This skill checks cost, hardware and host only. Whether a result can be trusted (enough iterations,
    variance, a real difference between runs, correct outputs) is the job's own responsibility.

## Workflow for a GPU job

1. **Size it**: `budget` for the workspace's settings; memory, precision, GPU count → `pick` (own GPUs from the
   settings first) → candidates that fit, a debug GPU and a pinned GPU.
2. **Start from `assets/job_template.py`**: copy it and `scripts/ledger.py`; edit CONFIG and the three hooks.
3. **Check and estimate**: `check job.py`; `prices`; `cost <gpu> <minutes> --runs R --startup-min S`.
4. **Smoke**: `modal run job.py` (debug GPU, tiny config, short timeout; `--model <repo>` to cache weights).
   Fix until clean.
5. **Choose the GPU** (when the job is big enough to matter): `modal run job.py --mode compare --gpus A,B,C`, then
   `value ./ledger --label compare-<label> --work N`; pin the winner as MEASURE_GPU.
6. **Smoke the target**: `modal run job.py --mode target-smoke` (each setup once, on the pinned GPU).
7. **Measure**: `modal run --detach job.py --mode measure --label <what-changed>`
   (`--sweep sweep.json` for your own sweep).
8. **Collect**: `modal volume get --force results ledger .`; `spend ./ledger --phases`. If `setup` dominates,
   read the startup log (rule 5) before running more.

## Scripts and assets

Standard library only; everything but `prices` and `running` works offline.

```
python3 <skill-dir>/scripts/modal_lookup.py <command> [args]
  version                     installed modal client and Python; the auth profile in use
  prices [--refresh] [--set RESOURCE=$/s ...] [--show-raw]
                              current per-second rates, source and age ($MODAL_GPU_RATES file as fallback)
  gpus [filter]               gpu= strings: VRAM, compute capability, FP8/FP4, $/h, notes
  pick --vram-gb N [--fp8|--fp4] [--count N] [--min-cc X.Y]
                              own GPUs (from the settings): fit, reachable; then Modal GPUs,
                              cheapest first; unpinned ones marked
  cost <gpu> <minutes> [--count N] [--region-mult X] [--cpu C] [--mem G] [--runs R --startup-min S]
                              estimate; with --runs/--startup-min, separate runs vs one container
  value <dir|file>... [--label PREFIX] [--work N]
                              cost per unit of work by GPU from --mode compare records: $/h, units/s,
                              cost per unit, startup; with --work, the total and which GPU wins when
  spend <dir|file>... [--by label|day|gpu|status|commit] [--phases]
                              ledger records priced at current rates: failed, hung and unfinished
                              runs, wrong cards, hosts that differ, uncommitted code, phase shares
  budget                      workspace settings: budget, billed spend since its start, what's
                              left, ask-first threshold, GPU limit, own GPUs and their access
  running [--probe] [--older-than MIN] [--gpu-limit N] [--container-limit N]
                              apps and containers now; --probe: GPU, utilization, cost so far,
                              GPUs in use vs the limit, idle GPUs flagged, commands to investigate
  check <file.py>...          errors (exit 1) and notes on GPU pinning, timeouts, images, Volumes,
                              secrets, downloads on GPU, idle billing, uncapped fan-out, retries,
                              missing fail-fast or watchdog; follows module-level constants
```

`scripts/ledger.py` runs **inside** the Modal function (`.add_local_python_source("ledger")` on the image):

```python
import ledger
ledger.expect_gpu("B200")                                   # raises WrongGPU in seconds otherwise
with ledger.run("graphs-b1", gpu="B200", volume=results, stall_s=600) as rec:
    with rec.phase("load", max_s=1200):                     # past 20 min in this phase: hung
        model = load_model(...)
    with rec.phase("measure", max_s=300):
        for i in range(20):
            ...
            rec.beat(iteration=i)                           # progress, inside the loop: resets stall_s
    rec.note(median_ms=6.1)
```

A record holds time, hardware, host and provenance (pass `provenance=ledger.provenance(config)`, captured on your
machine), not money; `spend` prices it later. Details: `operations.md` §2. Off Modal it is plain Python: it records
`"platform": "own"` and the hostname, and writes `./ledger` unless given `out_dir=`.

**Workspace settings** (`modal-gpu.json` in the project folder or a parent; `MODAL_GPU_*` variables override):

```json
{"gpu_limit": 5, "budget_usd": 30, "budget_since": "2026-12-01", "ask_above_usd": 5,
 "own_gpus": [{"name": "RTX 5080", "vram_gb": 16, "fp8": true, "fp4": true, "access": "ssh gpu-box",
               "notes": "shared: ask before runs over an hour"}]}
```

**Assets.** `job_template.py`: a generic job for any framework: three hooks (`setup`, `run_case`, `teardown`;
the example times PyTorch matmuls), a CPU download function, `smoke`, `target-smoke` and `measure` modes, the
ledger with provenance, and the worst case checked against the workspace budget before any GPU starts
(`--confirm-spend` past the ask-first threshold); it passes `check`. `concurrency_probe.py`: measures the
workspace's real GPU limit (about $0.15).

## Cheat sheet

**Run** `modal run f.py` (stops when you disconnect) · `modal run --detach f.py` · `modal run f.py::fn` ·
`modal serve f.py` · `modal deploy f.py`.
**Classes** `@app.cls(gpu=...)` + `@modal.enter()` to load once; `Model().generate.remote(x)`.
**Fan-out** `f.map(xs)` (`return_exceptions=True`) · `f.starmap(...)` · `f.spawn(x)` then
`modal.FunctionCall.from_id(id).get(timeout=0)`; results kept 7 days.
**Images** `debian_slim()` + pip `torch` for most CUDA work; `nvidia/cuda:*-devel` only for `nvcc`. Hosts run
driver 620.70 (CUDA 13.5 API); B300 needs CUDA ≥ 13.1. `MODAL_FORCE_BUILD=1` rebuilds everything.
**Volumes** `modal.Volume.from_name(name, create_if_missing=True, version=2)` · `modal volume ls|get|put|rm` ·
others see writes after `commit()` + `reload()`.
**Debug** `modal shell f.py::fn` · `modal shell <container-id>` (py-spy) · `modal container list|exec` ·
`modal app logs <app> -f` · `MODAL_TRACEBACK=1`.
**Billing** `modal billing report --for today --json` · `modal billing summary` · spend limit: dashboard
/settings/usage (no CLI).

## Review checklist (any Modal job)

- [ ] Needs Modal at all: own GPUs checked first (`pick`), and why not one of them
- [ ] GPU from `pick`, chosen by cost per unit (`value`) when it matters; debug GPU same precision; measurement
      GPU pinned and target-smoked
- [ ] Base image tagged, packages pinned, `add_local_*` last; weights on a Volume filled by a CPU function
- [ ] Cache Volumes checked to fill; startup log read for what dominates `setup`
- [ ] One container per sweep; cases grouped under each setup
- [ ] `expect_gpu` first; `timeout` about 2× expected; watchdog limits from past phase times; no `retries`
- [ ] No idle GPU billing; fan-out capped; the workspace GPU limit known
- [ ] Long requests to one server: number at once within cache tokens ÷ longest request; cache hit rate watched
- [ ] Tokens from a Secret; spend limit set; rates current; `check` clean
- [ ] Within the workspace budget, approval asked above its threshold; run from committed code
- [ ] Cost estimated before; `spend --phases` read after; hosts compared before comparing timings
- [ ] Long runs: run id passed in, atomic checkpoints committed to a Volume, resume tested, `--detach`

## References (read the one you need)

| File | Read when |
| --- | --- |
| `references/cost.md` | money: GPU time on downloads and startup (what's cacheable, measured), one container per sweep, debug vs pinned GPUs, choosing a GPU by cost per unit, the ledger, `spend` and provenance, failing fast, budgets, spend and plan limits, idle billing, smaller levers, iterating against a warm server |
| `references/operations.md` | jobs that are running: the workspace GPU limit and queueing, the watchdog and ledger records, hung or slow, how many long requests one server can hold |
| `references/training.md` | training, fine-tuning and other long runs: resuming after preemption or crashes, checkpoints, `--detach` and `spawn`, multi-GPU and multi-node, data, watching a long run |
