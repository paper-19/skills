# Where variance comes from

## Finding the layers, for any experiment

1. List everything that differs between two measurements of the same setting: the input, the repeat, the
   process, the machine, the build, the day, the seed, the person scoring.
2. Nest them: which contain which (repeats inside a process, processes on a host; samples inside an input).
3. Mark the layer the claim is about (inputs in general? machines of this type?). That layer is the unit.
4. In a pilot, measure the spread at each layer; repeat most at the layer that varies most per unit of cost.
5. Anything that isn't randomised and lines up with the arm (all of A on Monday) is a confound, not a layer.

The sections below are worked examples for common kinds of experiment.

## Layers in general

Variance comes in layers. Each layer below the one a claim is about adds noise; each layer above it is what the
claim generalises to. Measure across the layer you claim about, and treat everything below it as within-unit
noise.

**Plan repetitions per layer.** Measure the variance at each layer in a pilot, then add repetitions where the
variance is largest per unit of cost. Ten thousand iterations in one process can't average away
process-to-process variance; a few more processes can (Kalibera and Jones, arXiv 2007.10899).

## Timing and throughput

Layers, inner to outer: iterations within a process → processes on one host → hosts of one type → hardware types.

- **Warmup**: compilation, autotuning, cache and allocator warm-up, clock ramp. Drop it; `stats.py timing` estimates
  where it ends, but look at the series: a slow decay or a step can fool any automatic cut.
- **Drift**: thermals, clock changes, background load, memory fragmentation, other tenants. Interleave A and B
  (A B A B …) within a process or across alternating processes so drift hits both equally.
- **Autocorrelation**: consecutive iterations share state, so a thousand iterations are worth far fewer
  independent ones. Compare A and B across processes or runs (several per arm), using each run's median as one
  unit, rather than pooling iterations.
- **Tails**: latency is skewed and heavy-tailed. Report the median and the percentiles that matter (p90, p99);
  the mean is pulled by rare stalls. p99 needs hundreds of steady-state values to estimate at all.
- **Host differences**: on shared or cloud machines, CPU model, clocks and neighbours vary between hosts of the
  same nominal type. A comparison is only clean within one host, or with hosts as paired units; never compare A on
  one host with B on another and call the difference an effect. On cloud instances, randomised interleaved trials
  on the same instance detected slowdowns under 10%, where a single trial could detect only slowdowns above 20%
  (Laaber et al., EMSE 2019). On noisy shared machines, running A and B at the same time ("duet") cancels much
  of the interference (Bulej et al., arXiv 2001.05811).
- **Setup details**: environment size, link order and memory layout can change timings enough to flip a
  conclusion (Mytkowicz et al., ASPLOS 2009). Randomise them across runs, or rebuild between runs if layout can
  vary, so their effect becomes noise instead of bias.
- **Failures**: timeouts, crashes and out-of-memory runs are data. Count them per arm; an arm that fails on its
  hardest cases looks faster on the rest.
- **Order and caching**: the first configuration measured often pays for warm caches the second gets free.
  Randomise order, or run each configuration in its own fresh process.

## Model behaviour (accuracy, sampled outputs, diversity, judgments)

Layers: samples of one prompt → prompts → prompt sets or tasks → models.

- **The prompt is the unit.** Several samples per prompt reduce noise within the prompt but don't add prompts.
  Analyse per prompt (`--pair prompt` or `--cluster prompt`); sample counts per prompt only tighten each prompt's
  estimate. Don't raise or lower the sampling temperature to reduce variance: that changes what is measured
  (Miller, arXiv 2411.00640).
- **Pair across settings**: the same prompts for every setting. Prompt difficulty is usually the largest source of
  variance, and pairing removes it.
- **Sampling seeds**: fix them to make reruns reproducible, but vary them when the claim is about the setting
  rather than one draw; seeds are then a unit too.
- **LLM-as-judge**: judges have their own variance and biases (position, length, self-preference), and the same
  judge can flip between runs. Validate the judge and its prompt template together; score each pair in both
  orders; check agreement on a subset before trusting a difference smaller than the judge's own disagreement.
- **Metric ceilings and floors**: near 0% or 100% accuracy, differences compress and intervals are asymmetric; use
  `prop` (Wilson) rather than a normal interval.
- **Prompt-set generalisation**: a result on one prompt set is a result about that set. Claims about a task need
  more than one set, or a set sampled from the task.

## Training and fine-tuning

Layers: steps → seeds → data orderings and splits → hyperparameter settings.

- **Seeds are the unit.** One run per setting is an anecdote; differences between seeds of the same setting are
  often as large as the differences between settings. Three seeds is a floor for exploratory comparisons.
- **Vary every source of randomness you can** (initialisation, data order, augmentation, data split) rather than
  fixing all but one: in Bouthillier et al. (arXiv 2103.03098) this was both closer to the true variance and
  cheaper than the alternatives.
- **Pair seeds across settings** (same seed, same data order) where the training stack allows it.
- **Compare at matched budgets**: steps, tokens or compute, stated. A curve that crosses later is a different claim.
- **Checkpoint selection**: picking the best checkpoint by the evaluation metric inflates it. Select on a separate
  split, or report the final checkpoint.

## Interpretability and analysis experiments

Layers: tokens or positions → prompts → prompt distributions → models.

- **Prompts, again, are usually the unit**; tokens within a prompt are correlated.
- **Many components, many tests**: scanning layers, heads or features is a multiple comparison. Treat a scan as
  exploratory and confirm the top findings on fresh prompts.
- **Baselines for effects**: an ablation or patching effect needs a comparison (random components, a shuffled
  control) to say whether it is large; report the effect against that distribution, not against zero.
