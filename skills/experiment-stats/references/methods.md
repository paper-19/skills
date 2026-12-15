# Methods: which to use, how each fails, and the numbers behind the choices

## Intervals at small N

| Data | Use | Avoid | Why |
|---|---|---|---|
| Means, 5–40 units | t on unit means (paired differences, or Welch) | Normal-approximation and bootstrap intervals | In simulation, t held 94–96% coverage on normal and heavy-tailed data at 10–40 units; bootstrap percentile held 90–94% |
| Skewed or multiplicative values (latency, cost, speedups) | t on logs, reported as a ratio of geometric means | t on raw values | On lognormal data, raw t held only 84–89% even at 40 units; paired log-ratio t held 94–95% at 5–20 units |
| Medians, percentiles | Bootstrap (BCa) over units | Reading them as exact | No simple formula; the bootstrap runs narrow under ~40 units, so treat a 95% interval as ~90–94% |
| Pass/fail rates | Jeffreys (Beta) or Wilson | Normal approximation | At small N normal intervals under-cover; Wilson and Beta-Bernoulli intervals keep nominal coverage (Bowyer et al., ICML 2025) |
| Difference of two rates, different items | Beta posteriors (Jeffreys priors); Newcombe as a check | Normal approximation | As above |
| Pass/fail on the same items for both arms | Paired t on per-item 0/1 differences | Treating the arms as independent | Pairing removes item difficulty, often the largest variance |

## Units and pairing

- Analyse at the unit: average rows within a unit first (`--pair` or `--cluster`). Ignoring clustering made
  error bars up to ~3x too narrow on public evaluations (Miller 2024).
- Pair whenever both arms ran on the same units. The tighter the correlation between arms (printed by `ci`),
  the more pairing saves.

## Detection floor and sample size

- The floor is about (t₀.₉₇₅ + t₀.₈) standard errors: the effect a design detects with 80% power at 5%
  two-sided. Report it with every null.
- Plan on the smallest effect that matters, never on an effect measured in a pilot: pilot effects are too noisy
  to plan on (Leon, Davis and Kraemer 2011).
- Plan on an upper confidence limit of a pilot's SD, not the SD itself: the point estimate leaves the study
  underpowered about half the time. At 20 pilot units the 80% limit raises N about 1.4x (Browne 1995).
- Give a range of effect sizes, not one N; halving the effect needs four times the units.
- If the budget fixes N, say so and report the floor it reaches: that is a valid justification, and the floor
  is then the effect the study can speak to (Lakens 2022).
- Never compute "observed power" from the effect just measured; report the floor and the interval instead.

## Equivalence

Two one-sided tests: the effect is within ±M if the 90% interval lies inside ±M. That can hold while the 95%
interval excludes zero: the effect is real and smaller than M, reported as "detected, smaller than the margin".
M is chosen before the data, and is the same number used for sizing. Showing equivalence needs more units than detecting a difference of the
same size; a go/no-go test sized only for detection usually can't come out negative.

To show the opposite, that an effect is at least M, the whole 95% interval must lie beyond M on the side claimed. An
effect whose true size is exactly M will almost never show that, so size the test for the larger effect expected.

## P(B > A)

The probability that B beats A on a random unit (Bouthillier et al. 2021): a lower interval bound above 0.5
says B usually wins; an upper bound below about 0.75 says it rarely wins by much. It complements the mean,
which a few large wins can carry.

## Stopping

Fixed N for go/no-go tests and confirmatory runs. Stopping at the first significant look inflates false positives
(five looks at 5% give about 14%). If runs must stop early, use a sequential design planned in advance.

## Multiple comparisons

Holm for claims (any false claim); Benjamini-Hochberg for screening many candidates before confirming the top
ones on fresh data. Or keep the scan exploratory and confirm what stands out.

## Script thresholds

| Constant | Value | Reason |
|---|---|---|
| `AUTOCORR_FLAG` | lag-1 r > 0.2 | With r = 0.2 the effective sample is (1−r)/(1+r) ≈ 0.67 of n, so iid intervals are ~20% too narrow; below it the error is smaller than other noise |
| `OUTLIER_IQR` | 3 × IQR | Tukey's "far out" fence: on normal data about one value in 400,000 lies beyond it, so a flag is a real tail event |
| `BOOT_SMALL_N` | 40 units | In our coverage checks bootstrap intervals reached ~94% only near 40 units |
| `CONFOUND_V` | Cramér's V > 0.5 | A setup column (host, date, batch) mostly tied to the arm; 0.5 is Cohen's "large" association. Complete separation is always flagged |
| `SRM_P` | p < 0.001 | The arm-count alarm level A/B-testing platforms use, strict to avoid false alarms |
| Warmup | MSER-5 | Minimises the standard error of what remains (White 1997; the batch-of-5 variant, White et al. 2000); overshoots when the series drifts, which the script flags |
| Pilot SD limit | 80% upper limit | Browne's recommended level; 90–95% is more conservative and costlier |

## Sources

Miller, "Adding Error Bars to Evals", arXiv 2411.00640. Bowyer, Aitchison and Ivanova, "Don't Use the CLT in LLM
Evals With Fewer Than a Few Hundred Datapoints", ICML 2025, arXiv 2503.01747. Bouthillier et al., "Accounting
for Variance in Machine Learning Benchmarks", MLSys 2021, arXiv 2103.03098. Lakens, "Sample Size Justification",
Collabra 2022. Leon, Davis and Kraemer, J Psychiatr Res 2011. Browne, Stat Med 1995. Kalibera and Jones,
"Quantifying Performance Changes with Effect Size Confidence Intervals", arXiv 2007.10899.
