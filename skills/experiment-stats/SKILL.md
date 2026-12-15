---
name: experiment-stats
description: Design and read small experiments so their numbers can support the claim made from them, including "no, it doesn't work". Sorts each experiment into a tier (smoke, exploratory, go/no-go test, confirmatory) by the decision it feeds, and says what each tier can and can't conclude; finds the unit of replication; sizes samples from a pilot; checks a go/no-go test can come out negative; reports every result with its detection floor; handles paired and clustered data, proportions, timing series (warmup, drift, autocorrelation, tails), equivalence and multiple comparisons; and judges afterwards what the results support and whether they can be trusted. Use when planning an experiment, pilot or benchmark, choosing how many samples, runs or seeds, comparing two settings, deciding whether a difference or a null result is real, or before writing a claim from data. Not for observational studies, always-on A/B tests or human-participant studies. Includes `scripts/stats.py` (numpy, scipy).
---

# Experiment statistics

Make an experiment's numbers able to carry the claim made from them, and no more. Most of the damage done by
small experiments comes from two mistakes:

- **A weak null read as a negative.** Twenty test cases "show nothing", and an idea with a real but modest effect
  is dropped. The experiment couldn't have seen the effect; it says nothing about it.
- **The wrong unit counted.** A thousand measurements from twenty inputs, or ten thousand iterations in one process,
  treated as a thousand or ten thousand independent observations. The intervals come out several times too narrow
  and the result looks certain.

Rigour belongs to the claim, not the experiment. A quick, rough run is the right tool early on, as long as what is
concluded from it is no stronger than its design.

## Tiers

Label every experiment with the decision it feeds, before running it. The tier sets the minimum design and limits
the conclusions.

| Tier | Feeds | Minimum design | Can conclude | Can't conclude |
|---|---|---|---|---|
| **Smoke** | Does the setup run and measure the right thing? | Anything | The setup works | Anything about the effect |
| **Exploratory** | Where to look: which setting, metric or range; rough size and direction | Small N, one host, many metrics, nothing fixed in advance | "Visible at this N"; direction; what to test next; "no effect larger than the floor here" | That an effect is absent; precise sizes; anything picked after seeing the data, without a fresh run |
| **Go/no-go test** | Continue or stop | Threshold and analysis written first; N checked so the result can come out negative at the smallest effect that matters | Continue; or stop because the effect is shown smaller than the threshold (equivalence) | That the idea fails outside the tested setting |
| **Confirmatory** | A claim others will rely on | Analysis fixed in advance; replication across the units that vary (hosts, seeds, input sets); multiple comparisons handled; audit | The claim, with its interval | More than was measured |

- **Exploratory work should stay cheap and loose.** Several varied runs beat one careful one while the question is
  still forming. Don't impose go/no-go machinery early; it slows exploration and buys nothing.
- **Data that suggested a question can't answer it.** Whatever stood out in exploration gets a fresh run before it
  is treated as found. This rule is what lets exploration be loose.
- **Moving up a tier is explicit**: write the threshold, size the sample, run again. Re-reading exploratory data
  with stricter methods does not make it a go/no-go test.

## Rules (every time)

1. **State the claim as a comparison with a size**: "B is at least 5% faster than A on X", "accuracy drops by
   more than 3 points on the long inputs". Name the **smallest effect that matters**; without it, no sample size can be
   computed and no null can mean anything.
2. **Find the unit of replication**: what varies independently. Inputs (prompts, queries, files, users), not
   repeated measurements of one input; processes or hosts, not iterations; seeds, not steps. Count units, analyse at the unit, and claim only at the level that
   varied (`references/variance.md`).
3. **Pair when you can.** The same inputs, seeds or hosts for A and B remove the variation between units from
   the comparison, often cutting the N needed several-fold.
4. **Every result carries its detection floor**: the smallest effect the design would have detected. A null is
   reported as "no effect larger than about X at N", never as "no effect".
5. **"Detected" only means "not zero".** It doesn't show a claim of "at least X". Give the threshold as `--margin`,
   and read the verdict against it:
   - *detected, beyond the margin (higher or lower)*: the whole 95% interval is past the threshold. Supports "at
     least X", if that is the direction claimed.
   - *detected, margin not shown*: real, but the intervals don't settle whether it reaches the threshold.
   - *detected, smaller than the margin*: real, but the 90% interval lies inside ±threshold. Supports stopping.
   - *equivalent*: the 90% interval lies inside ±threshold and zero isn't excluded. Supports stopping.
   - *inconclusive*: none of these. A result about the design, not the idea.
6. **Interleave and randomise.** Run A and B alternately or in random order, not all of A then all of B, so drift
   (thermals, caches, load, time of day) can't pose as an effect.
7. **Fix N before a go/no-go test, and don't stop early because a result looks significant.** Checking five times
   and stopping at the first p < 0.05 makes "5%" closer to 14%. Stopping once an interval is narrower than a
   target is milder but still costs coverage; plan it, and use a higher confidence level if you do.
8. **Every planned unit is accounted for.** Count failed, crashed and timed-out runs per arm and report them; never
   drop them silently. Failures that differ by arm bias the comparison toward the arm that failed on the hard
   cases. Check each arm got the units it was meant to (`--expect 1:1`); a mismatch means something upstream is
   broken.
9. **Randomise what you don't control.** Order, placement and setup details (environment size, link order, file
   layout, which host, time of day) can flip results on their own. Randomise or balance them across arms, and
   never let one coincide with the arm (all of A on host 1, all of B on host 2): that comparison is not
   interpretable, whatever the numbers say.
10. **Ratios come with their absolute values.** "1.08x faster" also gives both times and the baseline's setup;
    a speedup over a weak baseline is not a speedup.
11. **Keep the raw data.** Per-unit values, not only summaries, with the run's identifier, so any number can be
    recomputed and re-cut later.

## Before the run

1. **Tier and claim.** Choose the tier; write the claim (rule 1) and, for a go/no-go test, the threshold that ends it.
2. **Unit.** Name it (rule 2); decide whether A and B can share units (rule 3).
3. **Spread, and repetitions per level.** From a pilot or earlier run, or a stated guess marked as such. Take
   only the spread from the pilot's numbers, never the effect size: pilot effects are too noisy to plan on. `stats.py size
   pilot.csv --col X --by arm --a A --b B --pair unit --delta D` plans on an upper confidence limit of the pilot's
   spread and prints a range of effect sizes, not one number. When variance has several levels (builds,
   processes, iterations; inputs, repeated measurements), add repetitions at the level whose variance is largest; more
   iterations within one process rarely help (`references/variance.md`).
4. **Why do runs fail?** Before fixing a go/no-go test, read the pilot's failures, not only its pass rate: all of
   them if there are few, otherwise about 20 per arm drawn at random. Give each a cause, count the causes per
   arm, and name the main one. Then ask whether the test would mostly measure that cause instead of the claim (a
   tool misused, a loop repeating itself, a parser rejecting good answers). If it would, fix the setup and
   pilot again, or rewrite the claim to be about that cause. A pilot can clear its bar and still measure the wrong
   thing.
5. **Can it come out negative?** For a go/no-go test, size for equivalence (`size ... --equiv`): the N at which the
   threshold could be shown not to be met. If the budget can't reach it, the run is exploratory: say so before
   running, and say what floor it will have (`size ... --n N`).
6. **Write the analysis down**: metric, statistic (mean, median, a percentile), comparison, threshold, and which
   comparisons will be made. For confirmatory work, this is fixed; for exploratory work, it is a note of intent.

## Reading results

| Data | Method | Command |
|---|---|---|
| A against B, means, shared units | Paired t on unit means | `ci FILE --col X --by arm --a A --b B --pair unit` |
| One column of per-unit differences (or ratios) | t against 0 (or on logs, against 1) | `ci FILE --col diff --margin D` (ratios: `--log`) |
| Some rows of a larger file | Any of these, on the matching rows | `ci ... --filter COL=VALUE` |
| Several rows per unit (repeats per input) | Average within the unit first | `--pair input` (shared) or `--cluster input` (independent arms) |
| Timings, speedups, anything skewed or multiplicative | t on logs: ratio of geometric means | `ci ... --log` |
| Medians, percentiles | Bootstrap over units (runs narrow under ~40 units) | `ci ... --stat median` |
| Which arm usually wins | P(B > A) for a random unit | printed by `ci` |
| Pass/fail counts on different items | Jeffreys or Wilson; Beta posteriors for a difference | `prop 14/20 [9/20]` |
| Pass/fail on the same items for both arms | Paired t on per-item 0/1 | `ci ... --pair item` |
| "No meaningful difference" | 90% interval inside ±margin: equivalent, or detected but smaller than the margin | `ci ... --margin D`, `prop ... --margin D` |
| A timing series from one run | Warmup, drift, autocorrelation, tails, failures | `timing FILE --col ms` |
| Several comparisons | Holm (claims) or Benjamini-Hochberg (screening) | `adjust p1 p2 ...` |

`ci` also flags failed rows per arm, arm-count mismatches (`--expect`) and any column that separates the arms
completely (a host or date that coincides with the arm).

Details, assumptions and failure cases: `references/methods.md`.

**Report each result in one line** with what a later reader needs to weigh it:

```
<claim>: <effect> [95% CI lo, hi]; <tier>; N = <n> <units> (<paired/clustered>); floor ≈ <x>; <verdict>; <run id>
```

For example: "B faster than A: 1.07x [1.03x, 1.11x]; exploratory; N = 12 processes (paired by host); floor ≈
±0.05x; detected (size not tested); run sweep-3".

`ci` and two-arm `prop` print this line as `RESULT:` when given `--claim`, `--tier` and `--run`. **Quote the line whole**
wherever the result goes next (notes, summaries, idea records, a decision): a paraphrase keeps the verdict and drops
the tier and floor, and an exploratory null then reads as "it doesn't work". Without a margin, a null is written
"not detected (absence not shown)", never "no effect", and a detection "detected (size not tested)".

**Record every analysis of a claim** with `--record FILE` (one file for the work, on persistent storage), including
the ones that looked uninteresting. `stats.py looks FILE` then counts, across sessions, how many analyses, metrics
and repeated checks a claim has had: the numbers rules 7 and 8 and the multiple-comparisons check need, which no
single context can see once the work spans days.

## After the run: what the results support

Before writing a claim from results:

- **Supported, partly, or not**: which part of the claim the interval supports, which it doesn't, and what
  evidence is missing. Rewrite the claim to what was shown; "faster on small inputs on this machine" is not "faster".
- **Tier honesty**: the conclusion fits the tier's row in the table; exploratory findings are labelled as such.
- **Integrity**:
  - every number traces to raw data from the named run, recomputed from it, not copied from a log line;
  - the baseline ran in the same conditions (same host type, versions, settings, time window, interleaved);
  - nothing dropped without a stated reason decided before seeing the effect: outliers, failed runs, seeds;
  - the best of several runs or seeds isn't reported as typical;
  - normalisation, baselines and denominators are stated, and don't hide a change in the other direction;
  - outputs were checked, not only timed: a faster run that computes something different is not faster.
- **Multiple comparisons**: if many settings or metrics were looked at, say how many, and adjust or label the
  result exploratory.

## `scripts/stats.py`

Needs numpy and scipy; `uv run <skill-dir>/scripts/stats.py ...` installs them on the fly. Input is CSV with a
header row, or JSON lines (dotted names reach nested fields: `--col notes.median_ms`).

```
stats.py ci FILE --col X [--by G --a A --b B] [--pair KEY | --cluster KEY] [--log] [--stat mean|median|pNN]
            [--margin M] [--expect A:B] [--filter COL=VALUE ...] [--json]
    estimate with 95% and 90% intervals, p, detection floor, P(B > A); failures, arm counts, confounded columns;
    with --margin a verdict: DETECTED, then BEYOND THE MARGIN (HIGHER or LOWER), MARGIN NOT SHOWN or SMALLER THAN THE
    MARGIN; EQUIVALENT; or INCONCLUSIVE
    without --by: describes one column; with --margin, --claim, --tier, --run or --record, tests it against 0 (--log: 1)
    --filter keeps matching rows (COL!=VALUE excludes; repeat to combine) and is named in the RESULT line
stats.py prop K/N [K/N] [--margin M]
    Jeffreys and Wilson intervals; Beta-posterior interval for B - A (Newcombe alongside); floor
stats.py size (--sd S | --p P | FILE --col X [--by ... --pair KEY] [--log]) (--delta D | --n N) [--equiv] [--fail R]
    units needed over a range of effect sizes, planned on the 80% upper limit of a pilot's SD; or the floor at N
    for a pilot column of per-unit differences, add --paired
stats.py timing FILE --col X [--warmup auto|N]
    warmup cut (MSER-5), median/p90/p99 with CIs; flags drift, autocorrelation, outliers, failures, long warmup
stats.py adjust P [P ...] [--method holm|bh] [--labels NAME ...]
    adjusted p-values; --labels says what each compares, and is required with --record
stats.py looks RECORD [--claim TEXT]
    per claim: analyses, metrics, tiers, every RESULT line; warns on repeated go/no-go looks; p-values to adjust
ci, prop (two arms) and adjust also take --claim TEXT --tier smoke|exploratory|go-no-go|confirmatory --run ID --record FILE
```

Methods were chosen by coverage on simulated data, where t intervals on means and on logs held ~95% at 5–40
units and bootstrap intervals held 90–94% (`references/methods.md`). Checked against scenarios with known answers.

## Checklist

- [ ] Tier chosen before running; conclusions within the tier's row
- [ ] Claim stated as a comparison with the smallest effect that matters
- [ ] Unit of replication named; analysis at that unit; paired where possible
- [ ] Before a go/no-go test: pilot failures read in each arm, main cause named, and it isn't what the test measures
- [ ] N sized from a pilot or a stated guess; a go/no-go test can come out negative (or is relabelled exploratory)
- [ ] N fixed before a go/no-go test; no stopping on significance
- [ ] A and B interleaved or randomised; no setup factor coincides with the arm
- [ ] Failures counted per arm; arm counts as intended; raw per-unit data kept with the run id
- [ ] Every result reported with its interval, N, unit, floor and verdict, as the RESULT line quoted whole;
      ratios with their absolute values
- [ ] Every analysis of the claim in the record; `looks` checked before claiming
- [ ] Integrity checks done; claim rewritten to what was shown
