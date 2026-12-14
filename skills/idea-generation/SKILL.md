---
name: idea-generation
description: Generate research ideas from observations instead of from reading the literature. Mines recent releases, documentation and technical reports (model cards, changelogs, specs), the open questions authors name themselves, GitHub issues many people want and nobody has fixed, changelogs, and surprises from profiling, sampling or measuring; turns each observation into a testable question through a set of lenses; and returns a batch of candidates, each tied to its observation, with a cheap first test that could come out negative and notes on who might already have done it. Use when asked for research ideas, "what could we work on", "find me something to test", "brainstorm directions", to refill a list of open ideas, or to turn a surprising result into questions. Produces candidates only: it does not judge novelty, plan experiments or rank by results.
---

# Idea generation

Produce a batch of research ideas worth checking. Each one starts from something observed, is phrased as a
question with a measurable answer, and comes with the cheapest test that could answer it.

The common failures, and why this skill is built the way it is:

- **Ideas from reading papers are usually taken.** Everyone reads the same papers; the gap a paper's future-work
  section names is the gap its authors and their readers are already filling. Ideas from observing something
  (a new release, a measurement, a sample, an issue thread) start where fewer people have looked.
- **Topics instead of questions.** "Looking at KV-cache compression" can't be checked or tested. "Does X still
  hold when Y" can.
- **Ideas too big to test.** An idea whose first test costs weeks is a plan, not an idea. The first test should
  be cheap and able to come out negative.
- **Early killing.** Judging novelty while generating discards ideas on a hunch. Generate first; record doubts as
  notes; leave verdicts to a proper check.
- **Narrowing without being asked.** A focus that suited an earlier task is not a standing filter. Use the scope
  the user gives now; if none, stay broad.

## Rules (every time)

1. **Every idea traces to an observation**, with a reference someone else can open: a release post, a model card
   section, an issue URL, a measured number with its run, a sample output. No observation, no idea.
2. **Prefer the recent and the specific.** Things released or reported in the last few weeks have had the fewest
   people look at them. Note the date of each observation. Mark one older than the batch's window (three months
   unless the user set another) as stale, and don't carry an earlier round's observations forward as recent.
3. **Phrase each idea as a question with a measurable answer**, and name the setting it is asked in (model,
   system, hardware, scale). Say what result would surprise you.
4. **Give each idea a first test that is cheap and can fail**: what to run, roughly what it costs, and what
   result would make the idea not worth pursuing. If the cheapest test is expensive, say so; don't hide it.
5. **Breadth first, judgement later.** Generate the whole batch before screening. Doubts become notes on the
   candidate ("may be in X's follow-up work"), not deletions.
6. **Note who is best placed to have done it.** The authors of the release, the project's maintainers, a lab
   known for the area. A candidate they would obviously have done already, or will do next month, is flagged,
   not dropped.
7. **Don't regenerate what is already recorded, but read kills by their strength.** If the workspace keeps idea
   records, read them first. Skip ideas that are open, or killed with verified evidence, unless the observation
   is new evidence. Bring back, flagged as revived, parked ideas and weaker kills (evidence not verified, a
   judgement call, a null from a small run) when this round's observations bear on them, and any kill whose
   `revive_if` (or equivalent) may now hold. List the other weak kills, a kill that records no evidence among
   them, with what would settle each, so the user can reopen them. A recorded kill is a claim, not a filter.
   Look at which kinds of ideas survived and which were killed, and why.
8. **Record where each idea came from** (`origin`, below). Over several rounds, that shows which sources produce
   ideas that hold up.

## Workflow

1. **Scope.** Take the area, constraints (budget, hardware, models) and anything to avoid from the request.
   Keep it as wide as the user left it.
2. **Read the record**, if the workspace keeps one (rule 7). Note the recorded ideas near this scope, the reasons
   ideas were killed, and the revive conditions that this round's observations could test. Tally the origins
   of past rounds' ideas, for step 7.
3. **Collect observations.** Aim for 15–30, from at least three kinds of source (`references/observations.md`):
   releases and reports, issues and changelogs, your own measurements and samples, forum threads. The number is
   there for spread: with only a handful, every candidate tends to come from one source and one lens, and most
   candidates fall at the next step anyway. Write each observation down with its reference and date before
   turning it into anything.

   If the request allows no compute, skip your own measurements and samples: use published numbers, other
   people's reported measurements and issue threads instead, and mark candidates whose observation you couldn't
   reproduce yourself as "observation not reproduced".
4. **Turn observations into questions** using the lenses below. Several lenses per observation; several
   observations per lens. Aim for more candidates than you will keep.
5. **Shape each candidate** (format below): question, observation, first test, who might have done it.
   Merge duplicates. Drop only candidates that break rules 1, 3 or 4 and can't be fixed.
6. **Order the batch** by what the first test would teach for what it costs, and by how exposed the idea is
   (rule 6). This is an order to check them in, not a verdict.
7. **Return the batch** with its spread: counts by origin and lens, beside past rounds' if the record has them.
   A spread narrowing round over round means the scope is shrinking without anyone deciding it; say so. If the
   workspace keeps idea records, offer to write the candidates in its format, as unchecked. What happens next
   (checking prior work, choosing, testing) is the user's or the workspace's call.

## Lenses

| Lens | Turns an observation into | Example shape |
|---|---|---|
| **Measure it** | A number nobody has published | "How much does X cost on Y, end to end?" |
| **Break it** | Where a claim stops holding | "Does X's result survive at Z scale / on W hardware / under load?" |
| **Explain it** | The mechanism behind an observed behaviour | "Why does the system do X; which part carries it?" |
| **Cross it** | A known method on a new object | "What does technique A reveal when applied to new system B?" |
| **Invert it** | The opposite assumption | "Everyone optimises X; what happens if X is free and Y is scarce?" |
| **Move it** | The same question in a new setting | "X was shown for one workload / language / model family; does it hold for another?" |
| **Price it** | A trade-off nobody has costed | "What does X save, and what does it cost in latency / memory / accuracy?" |
| **Combine it** | Two recent things that haven't met | "Release A enables B; has anyone used A to measure C?" |

For "Cross it" and "Move it", write down what could come out differently in the new place. If nothing could,
the candidate is a repeat of known work in new clothes; keep it only if you can name the difference.

## Candidate format

Return candidates in this shape, as a list in the reply or as files if the workspace keeps idea records (in its
format, marked unchecked):

```markdown
### <question, one sentence>

- **Observation:** <what was seen> (<reference>, <date>)
- **Origin:** release | report | issue | changelog | measurement | sample | forum | paper
- **Lens:** <lens used>
- **Setting:** <model, system, hardware, scale>
- **Would surprise:** <the result that would be news>
- **First test:** <what to run> · <rough cost> · <result that would end it>
- **Who might have it:** <authors, maintainers, labs> · <why they would or wouldn't have done it>
- **Notes:** <doubts, nearby work you remember (unverified), dependencies>
```

Nearby work recalled from memory goes in Notes marked "(unverified)": ids and titles from memory are often wrong.

### Example: a weak candidate and a strong one

Both start from the same (invented) observation: a database release note says a new query planner is "up to 3x
faster on analytical workloads".

Weak:

```markdown
### Is the new query planner faster?

- **Observation:** release note claims up to 3x on analytical workloads (<release URL>, <date>)
- **Lens:** Measure it
- **First test:** run some benchmarks
```

It repeats the vendor's own claim, names no setting, has no surprise and no cost, and its test can't fail in any
useful way: the vendor has already run the benchmark that shows 3x.

Strong:

```markdown
### Does the new planner's speedup survive on skewed data, where its cost model's uniformity assumption breaks?

- **Observation:** release note claims up to 3x on analytical workloads; the planner's design doc says its
  cardinality estimates assume uniform value distributions (<release URL>, <design doc URL>, <date>)
- **Origin:** release
- **Lens:** Break it
- **Setting:** the new release, standard analytical benchmark at one scale, with the data regenerated skewed
- **Would surprise:** the new planner slower than the old one on skewed data
- **First test:** run the benchmark's queries on uniform and skewed versions of the same data, old and new
  planner · a few hours on one machine · ends if the speedup holds within noise on skewed data
- **Who might have it:** the vendor (benchmarks on uniform data, by default) · the design doc's authors may
  have tested skew internally; nothing published
- **Notes:** skewed-data planner studies exist for older systems (unverified); none for this release
```

It ties two observations together, names the assumption that could break, says what result would be news, and
its first test is cheap and can come out negative.

## Batches

- **Generate in batches**, not one idea at a time: a batch shows whether the candidates all come from one source
  or one lens, and duplicates are easy to merge.
- **Check the spread before returning.** If most candidates share an origin or lens, go back to step 3 or 4 for
  the missing ones.
- **Expect most candidates to fall** at the next step. A batch of 20 that yields two or three worth testing is
  normal.

## Checklist

- [ ] Scope taken from the request, not narrowed beyond it
- [ ] Existing records read, if any; no regenerated ideas; weak kills and met revive conditions brought back,
      flagged
- [ ] Every candidate has an observation with a reference and date; stale ones marked
- [ ] Every candidate is a question with a setting and a surprising result named
- [ ] Every candidate has a cheap first test that can fail, with a cost
- [ ] Who might have done it noted; doubts kept as notes, not deletions
- [ ] Origins and lenses spread across the batch, and reported against past rounds
