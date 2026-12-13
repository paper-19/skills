# Cost on Modal: where the money goes and how to keep it

For short, repeated GPU experiments, most of the bill is time the GPU spends **not measuring**: downloading,
compiling, capturing graphs, sitting idle, or running until a timeout. This file covers six levers, roughly in
order of how much they save. Worked numbers below use Modal's published rates on 2026-12-13 (B200 $0.002081/s =
$7.49/h, RTX-PRO-6000 $0.000942/s = $3.39/h) and **stated assumptions** about timings; they illustrate the
arithmetic and will date. For real figures: `modal_lookup.py prices` (current rates) and
`spend ./ledger --phases` (your runs).

## Contents

1. Don't pay GPU rates for non-GPU work
2. Load once, measure many times
3. Debug cheap, measure pinned
4. Know what each run actually cost
5. Fail fast
6. Guardrails: budgets, spend limits, idle billing
7. Smaller levers
8. Iterating: when a warm server beats cold starts
9. Price-performance: choosing a GPU by cost per unit of work

Running jobs (concurrency, hangs, the watchdog, hung or slow): `operations.md`. Long runs and training:
`training.md`.

## 1. Don't pay GPU rates for non-GPU work

A GPU function bills from container start to exit, whatever the GPU is doing. Three things commonly run at GPU
rates for no reason:

**Weight downloads.** Loading by repo id (`from_pretrained`, or an engine given a repo name) on a cold cache
downloads inside the GPU container.
- Cache weights on a Volume (`HF_HOME` on the mount), so they're downloaded once per revision, not per run.
- Fill the cache from a **CPU-only function** (`download()` in `assets/job_template.py`). 19.5 GB at an assumed
  200 MB/s is ~100 s: $0.21 on a B200 versus $0.007 on a 4-core CPU function. Per run that's small; the real
  costs of downloading on the GPU are doing it on *every* run when no Volume is mounted, and timeouts when a slow
  download eats the GPU function's time budget.
- Pin `revision`: a moving `main` silently re-downloads when the repo changes.

**Startup: compilation, JIT, autotuning, graph capture.** An inference engine or compiled model can spend minutes
of GPU time starting: loading weights, compiling, JIT-building and autotuning kernels, capturing CUDA graphs. At 4
minutes, a startup costs $0.50 on a B200; across a day of short runs it's often most of the bill.
- **Read the startup log line by line first**, and time it: the ledger's `setup` phase, then the log's own
  timestamps for each step. Fix what dominates, not what's easy to cache.
- **Warnings about missing precompiled kernels are GPU time on every cold start.** Install them at image build
  instead. In testing, that cut a model's load from 163 s to 110 s and the smoke run's cost by a quarter. A build
  step that probes the GPU fails on Modal's CPU builders: build it with `gpu="T4"` (the cheapest); the layer is
  cached, so that's one short T4 build, not a GPU per run.
- **A cache Volume only helps if the cache fills.** Mount it on the framework's cache directory (or point the
  framework's cache variable at it), run once, then check: `modal volume ls <name>`. In testing, a compile-cache
  Volume stayed empty because that model ran with compilation off. Never mount a Volume on a path the image
  already fills (for example after a build step wrote kernels there): the container fails to start with "cannot
  mount volume on non-empty path".
- **Some startup can't be cached.** Measured on a B200: a per-process kernel JIT step (81–94 s) and CUDA graph
  capture (73–76 s) took as long in a fresh container after restoring everything they had written
  (`/root/.nv/ComputeCache`, the CUDA driver's PTX cache, and the framework's own caches). What's left is
  amortising the start: one container per sweep (§2), or a warm server while iterating (§8).
- **Graph capture scales with the batch sizes captured.** Capturing only the sizes a run uses cut capture from
  73 s to 2–8 s. Use the short list for smoke runs; keep the framework's default for measurements unless you've
  checked it doesn't change the result.
- **JIT and compile steps are CPU-bound**: the same step took twice as long on a host with half the CPU speed.
  Check the ledger's `host` record before comparing two runs' startup.
- For smoke runs that only check the code path, turn compilation and graph capture off if the framework allows
  (an eager or no-compile mode).

**Image builds.** A build step with `gpu=` bills GPU time for the build. Only attach a GPU when the build needs
one (e.g. a compile step that probes the device); most builds don't.

**Memory snapshots** (deployed apps only): `enable_memory_snapshot=True` with `@modal.enter(snap=True)` restores
CPU-side state on cold start; GPU snapshots (`experimental_options={"enable_gpu_snapshot": True}`) are alpha and
single-GPU. Worth it for a served model that cold-starts often, not for `modal run` experiments (ephemeral apps
don't snapshot).

## 2. Load once, measure many times

Every separate `modal run` pays container start, image pull, weight load and compile again. A sweep should run in
**one container**: build each setup (model, engine config, compiled kernel) once, then run every case (batch
size, lengths, shapes) on it.

Worked example (`modal_lookup.py cost B200 2 --runs 6 --startup-min 4`): six measurements of 2 minutes, 4-minute
startup.

| Layout | GPU time | Cost |
| --- | --- | --- |
| six `modal run`s | 6 × (4 + 2) = 36 min | $4.50 |
| one container, two setups × three cases | 2 × 4 + 6 × 2 = 20 min | $2.50 |
| one container, one setup × six cases | 4 + 6 × 2 = 16 min | $2.00 |

Startup was two-thirds of the naive bill. Options that need a new setup still rebuild it, but in the same
container the weights are in the page cache and in-memory caches are warm.

Measured on a B200 (an 18 GiB model, two setups × three cases in one container): 8.1 minutes, $1.01, of which
building the two setups was 55%. The second setup read its weights in 1.8 s against 5.5 s for the first (page
cache), and freeing the first in-process returned all its GPU memory. If a framework doesn't free memory
in-process, run one setup per call with `.map` over setups: still one image pull and warm caches per container.

## 3. Debug cheap, measure pinned

Most runs during development find bugs, not numbers. Run them on the **cheapest GPU that runs the same precision**,
and only the final measurements on the pinned target.

- Same precision on the same architecture family. For an FP4 workload, RTX-PRO-6000 (sm_120, about half a B200's
  rate) runs FP4; an L40S won't. `modal_lookup.py pick --vram-gb N --fp4`. But sm_100 (B200) and sm_120 can take
  different kernel paths: profiled, the same model ran different kernel libraries on the two cards. The cheap
  card tests plumbing, not the target's kernels, so give the pinned target a short smoke run before a long one.
- Timings never transfer between cards, and host-bound timings don't even transfer between two hosts with the
  same GPU. At batch 1 without CUDA graphs, latency tracks the host CPU: the same B200 config measured 58 and
  125 ms/token on different hosts. Compare graph-mode latency or GPU busy time from a profiler trace, and check
  the ledger's `host` record.
- Smoke config: tiny shapes, compile and graph capture off where the framework allows, short timeout.
- Worked example: ten 6-minute debugging runs are 60 minutes: $3.39 on RTX-PRO-6000 versus $7.49 on B200.
- Measurements go on a pinned type (`B200`, `H100!`, `A100-80GB`), never an unpinned one: `H100` may give you an
  H200 and `B200+` a B300 at the same price, which is good for throughput jobs and bad for comparisons.

## 4. Know what each run actually cost

Estimates before a run (`cost`) aren't enough; record what happened.

- `scripts/ledger.py` writes one JSON record per run to the results Volume: label, start, seconds, time per phase
  (`download`, `setup`, `warmup`, `measure`, `teardown`), the GPU requested, the fallback entry that matched (what's
  billed), the GPUs `nvidia-smi` saw, status and error, and on Linux the time the process ran before the first
  record. Failed runs are recorded too. Records hold no money: `spend` prices them at current rates, so a price
  change or a corrected rates file reprices old runs.
- One file per run, never a shared log: Volumes are last-write-wins, so concurrent containers appending to one file
  lose records.
- `modal volume get --force results ledger .`, then:
  - `modal_lookup.py spend ./ledger` totals by label (or `--by day|gpu|status`);
  - `--phases` shows how much went to loading versus measuring: the number to drive down;
  - it flags runs that landed on a different card than requested, and lists what failed runs cost;
  - `--by commit` groups runs by the code that produced them, and it flags runs from uncommitted code.
- **Provenance.** The template captures, on your machine, the git commit, whether the tree had uncommitted
  changes (with a hash of them, so two dirty runs can be told apart) and the full config
  (`ledger.provenance()`); the container adds package versions and `MODAL_IMAGE_ID`. A number in a note can then
  cite its run, and the run says which code, config, packages and image made it. Run jobs from a git repository:
  outside one, no commit is recorded.
- The ledger misses the image pull and container scheduling (before the process starts), so it undercounts
  slightly. For billed totals: `modal billing report --for today --json` (documented for Team
  plans; it also worked on the account this skill was tested with) or the dashboard.

## 5. Fail fast

A misconfigured job that runs to its timeout is the most expensive kind of failure: a wrong config that dies at a
60-minute timeout on a B200 costs $7.49; caught in the first minute, $0.12.

- `ledger.expect_gpu("B200")` first thing in the function: raises in seconds if the container has the wrong card
  (or none), before downloading or loading anything.
- **A watchdog instead of the timeout.** A hung job looks alive and bills until the timeout: a 60-minute B200
  timeout is $7.49; a 10-minute load limit that catches the same hang is $1.25. `ledger.run` stops it sooner
  (`max_s=` per phase, `stall_s=` with `rec.beat()`); never end a hang by exiting the process, which Modal reruns
  up to 8 times. How it works: `operations.md` §2. Set limits from the ledger's phase times (two to three times
  the usual), not guesses; first runs include JIT builds (section 1) and are slower.
- First run of anything new: the smoke config on the debug GPU with a 10–15 minute timeout.
- Set `timeout=` to about twice the expected runtime, not the 24 h maximum. Remember it applies per attempt.
- `retries=` on a GPU function repeats the whole run on failure: right for flaky infrastructure, wasteful for a
  bug. Default to none while developing.
- Watch the first minute of logs (`modal app logs <app> -f`) and `modal app stop <app>` as soon as something is
  wrong.
- Runs killed from outside (timeout, preemption, `modal app stop`) can't write a final record, so the ledger
  writes one when the run *starts* (`"status": "running"`). `spend` lists runs that started but never finished:
  each is a timeout, a preemption or a stop you should know about.

## 6. Guardrails

- **Workspace budget** (`modal-gpu.json`: `budget_usd`, `budget_since`, `ask_above_usd`). Before any GPU starts,
  the template compares the run's worst case with what's left (billed spend from `modal billing report`, which
  includes runs outside the ledger) and refuses if it doesn't fit; above `ask_above_usd` it refuses unless rerun
  with `--confirm-spend`, so an agent has to come back and ask. `modal_lookup.py budget` shows the state. Your
  own jobs get the same check from `ledger.check_budget(worst_usd)`. The billed figures lag a few minutes.
- **Spend limit.** Set a workspace budget and spend limit in the dashboard (Settings → Usage, /settings/usage).
  When the limit is hit, Modal stops workloads that would cost more. There's no CLI for it.
- **Plan limits.** Starter: $30/month of credits (~4 B200-hours), 10 concurrent GPUs and 250 containers
  (published), 1-day log retention. Team: $250/month, $100 credits, 50 GPUs, 30-day logs, per-environment budgets.
- **Concurrency** is a workspace-wide GPU count, can be below the published limit, and has no fair sharing between
  functions; idle warm containers keep their slots. Details and measurements: `operations.md` §1.
- **Idle billing.** A container bills until it exits.
  - `scaledown_window` keeps a GPU container warm after its last call. Five interactive calls with a 20-minute
    window: 100 idle minutes, $12.49 on a B200, against $0.62 with the 60 s default.
  - `min_containers=1` on a B200 is $179.80 a day whether or not anything calls it. `buffer_containers` likewise.
  - `@app.server` and deployed classes bill while up: `modal app stop` when done; `modal app list` to find
    leftovers.
- **Long runs**: `modal run --detach` so closing the laptop doesn't kill (and waste) a half-finished run, and
  checkpoint to a Volume so preemption (GPU work is preemptible and restarts on the same input) doesn't redo it.

## 7. Smaller levers

- **CPU and memory requests** bill at the higher of request and use; GPU functions rarely need more than a few
  cores. The CPU download function above uses 4 cores and 8 GiB: about $0.25/h.
- **Region pinning** multiplied the price by 1.15 (broad region) or 1.75 (narrow) in December 2026 (check the
  region-selection guide); `cost --region-mult X` applies it. Don't pin unless data locality or compliance needs
  it.
- **Multi-GPU** (`"H100:8"`) costs N× and waits longer for capacity; use it only when the model doesn't fit or
  you're measuring parallelism.
- **Egress** is $0.04/GiB: pull summaries back, not raw multi-GB traces, unless you need them locally.
- **Volume storage**: $0.09/GiB-month beyond 1 TiB free; clear old model revisions with `modal volume rm`.

## 8. Iterating: when a warm server beats cold starts

Rule of thumb: an idle GPU costs the same per second as one that's starting up. So **keeping a container
warm between iterations is cheaper whenever the gap between them is shorter than a cold start**, and you're
editing code that doesn't need a restart. With a 2–4 minute cold start (§1), iterating on client, benchmark or
analysis code every few minutes is cheaper warm.

The pattern that keeps the expensive part warm while you change the cheap part: **start the server once in a
GPU Sandbox and exec your code against it.**

```python
sb = modal.Sandbox.create(*SERVER_CMD, app=app, image=gpu_image, gpu="RTX-PRO-6000",
                          volumes=VOLUMES, timeout=30 * 60)   # SERVER_CMD: your server, listening on a port
sb.exec("python", "-c", WAIT_FOR_HEALTH).wait()
for each edit:
    p = sb.exec("python", "-c", client_code); p.wait(); print(p.stdout.read())
sb.terminate()   # always, in a finally: a Sandbox bills until it ends or hits timeout
```

**Tested** on an RTX-PRO-6000: an inference server was ready in 132 s; each iteration after that, a fresh Python
process sending one request, took 1.3 s. Ten iterations cold would pay ten starts (about 22 minutes, $1.25);
warm they pay one (about 2.5 minutes plus idle time between edits).

Limits:
- **Changing the server's own code** (the model, the framework, its config) needs a restart anyway.
- **Idle time still bills.** Set `timeout=` to the session you mean to have, terminate when done, and check
  `modal_lookup.py running` for leftovers. A forgotten Sandbox bills to its timeout and holds a GPU slot
  (`operations.md` §1).
- The app a Sandbox runs under (`modal.App.lookup(name, create_if_missing=True)`) stays listed as running after
  the Sandbox ends. It bills nothing without containers, but `modal app stop <name> --yes` keeps `running`
  clean.
- `modal serve` reloads on file changes, which restarts containers: good for web endpoints, not for keeping
  a model loaded.

## 9. Price-performance: choosing a GPU by cost per unit of work

`pick` and `prices` rank GPUs by dollars per hour. What a job costs is dollars per hour × hours, and the hours
depend on the card: **cost per unit = price per second ÷ units per second**. A B200 at nearly twice an H100's
rate is cheaper per result if it does more than twice the work, and often it doesn't. Only the job knows what a
unit is (a token, an image, a training step, a TFLOP), so the job declares it: in the template, `run_case`
returns `{"units": n}` and `UNIT` names it.

Startup is a fixed cost per container, so the best card also depends on how much work there is:

> total = startup seconds × rate + units × cost per unit

A cheap, slow card can win small jobs; past a crossover, the card with the lowest cost per unit wins.

Measured (PyTorch matmul, 4096 and 8192 cubed, one run per GPU): in bf16 the B200 was cheapest per TFLOP
($1.32 per million against $1.51 on an H100!, $2.26 on an L40S and $3.53 on an L4) despite ten times the L4's
hourly rate. In fp32 the order reversed: the L40S was cheapest and the B200 cost three times as much per TFLOP.
The best card depends on the work, so compare with the work you'll run.

**How:**
1. `pick` for the GPUs that fit memory and precision; take three or four from cheapest to fastest.
2. `modal run job.py --mode compare --gpus L40S,H100!,B200 --sweep real.json --label <what>`: the same setups and
   cases on each GPU, one container per GPU, in parallel up to the workspace GPU limit (one slot left free). Its
   worst case is every candidate running to its timeout, checked against the budget like any run.
3. `modal volume get --force results ledger .`, then
   `modal_lookup.py value ./ledger --label compare-<what> --work <units you'll run>`: per case, each GPU's $/h,
   throughput, cost per unit, startup and its cost, the total for that much work, and the crossovers.
4. Pin the winner as `MEASURE_GPU` (a pinned type: compare `H100!`, not `H100`).

**Keep it honest:**
- Compare at the operating point you'll run (batch size, lengths, precision, shapes): rankings change with it,
  and a smoke-sized case measures launch overhead, not the card.
- A unit has to be the same work on every card. Different kernels or precision paths (§3) can change the
  output; checking that is the job's own responsibility.
- Throughput that tracks the host CPU (§3) can rank cards differently on another day: `value` flags records
  whose hosts differ. Repeat a close call before acting on it.
- Startup in `value` is what the ledger saw (setup, host probe, process start); image pull and scheduling come
  on top. For a long job they don't matter; for a short one, use `cost --startup-min` with the real figure.
- It costs a few short runs. Skip it when the whole job is a few dollars; do it when the job is many times the
  price of the comparison.
