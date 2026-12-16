# Skills

Agent skills. Each folder in `skills/` is one skill, described by its `SKILL.md`.

| Skill | What it's for |
|---|---|
| `apple-hig` | Designing and reviewing macOS UI against Apple's Human Interface Guidelines |
| `experiment-stats` | Designing and reading small experiments: tiers, sample sizes, detection floors, paired and clustered data, timing series, equivalence |
| `extract-prose` | Making writing match a target style instead of sounding like an LLM |
| `gc-design-system` | Building and reviewing UI with the GC Design System (GCDS) |
| `gpu-profiling` | Timing and profiling NVIDIA GPU work: steady state, clocks, caches, launch overhead, Nsight Systems, Nsight Compute, torch.profiler |
| `idea-generation` | Generating research ideas from observations (releases, issues, measurements), each with a cheap first test |
| `modal-gpu` | Running GPU jobs on Modal cheaply: GPU choice, images, Volumes, cost ledgers, idle billing |
| `prior-work-check` | Checking whether a research idea has been done, reading the sources that would kill it, and recording kills so they can be revisited |
| `react-mapping` | Building maps in React with MapLibre GL JS and react-map-gl |

Skill descriptions should be max 1k characters, skills should be relatively agnostic to the workspace they're being pulled into, i.e, `gc-design-system` shouldn't need to make reference to the workspace that it's being utilized in, `modal-gpu` doesn't need to know about environments, actual research, serving engines, models, etc.

`evals/<skill>/` holds test scenarios for a skill: prompts, data and what a good answer must do. Run each prompt in a fresh context with and without the skill and compare. They live outside `skills/` so the answers aren't copied along with the skill.

`evals/run.py <skill>` does that with `claude plugin eval`: each run gets a clean folder holding only the scenario's
data, and a judge model scores each `expect` item. It calls models, which counts against your Claude plan's limits, or is
billed if you use an API key; start with `--dry-run`, then
one scenario (`--case ID --runs 1`). Results go to `evals/results/` (not committed). Runs are offline
unless `evals.json` lists domains under `web`, as `prior-work-check` does. `idea-generation` needs such a list too
before it's a fair test. After a web run, check the list of what each run opened for a warning that it found this repo.

## Use

Copy a skill folder into your agent's skills directory.

## Using skills together

Skills never name or call each other, and none assumes it is one step of a pipeline: each takes ordinary input
(a question, an idea, a data file) and returns ordinary output (candidates, a verdict and record, an interval).
Any order lives in the workspace that uses them, for example in its `AGENTS.md`:

```markdown
## Research workflow

1. New ideas: use idea-generation; save each candidate to `ideas/` as unchecked.
2. Before any work on an idea: use prior-work-check; update its record with the verdict.
3. For each open idea worth testing: use experiment-stats to write the claim, tier and N before running.
4. Run on the cheapest GPU that fits: use modal-gpu.
5. Read the results with experiment-stats; an inconclusive run leaves the idea open, not killed.
6. Before writing a claim up: run prior-work-check again on the claim as it now stands.
```

Each step can also be used alone or in another order: prior-work-check on an idea from a colleague,
experiment-stats on a benchmark with no idea record behind it, or idea-generation with no follow-up at all.

## Licence

[MIT](LICENSE). Some skills summarise third-party documentation (Apple's HIG, GCDS, MapLibre, Modal); those
works belong to their owners.
