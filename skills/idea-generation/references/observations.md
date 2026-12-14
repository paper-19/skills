# Where observations come from

Sources of observations, how to mine each, and what to look for. Record every observation with a reference
someone else can open and its date.

## Releases, documentation and technical reports

- **Read the parts people skip**: limitations, known issues, evaluation caveats, appendices, ablations that were
  mentioned but not shown, hyperparameters chosen without explanation.
- **Open questions the authors name**: "we leave to future work", "we do not know why", "surprisingly". Authors
  will chase the obvious ones themselves; the ones they name in passing are less contested.
- **Claims without numbers**: "efficient", "scales well", "robust" with no measurement behind it.
- **New capabilities**: a new architecture feature, a new configuration knob, open weights for something that was
  closed. Each makes some old question newly answerable.
- **Release dates**: the newer the release, the fewer people have measured it. Note how long it has been out.

## Issues, pull requests and changelogs

With `gh` installed and signed in:

```sh
gh search issues --repo <owner>/<repo> --state open --sort reactions-+1 --limit 30   # wanted, not done
gh search issues --repo <owner>/<repo> --sort comments --limit 30                   # argued about
gh search issues "<feature> slow OR regression OR unexpected" --repo <owner>/<repo>  # surprises users hit
gh search prs "<topic>" --repo <owner>/<repo> --state closed --merged=false --limit 30  # tried, not merged: why?
gh release list --repo <owner>/<repo> --limit 10                                     # then gh release view <tag>
```

- **Wanted and not done**: many reactions, no fix. Often blocked by something that is itself a question.
- **Closed unmerged**: someone tried; the last comments say why it failed or stalled.
- **Regressions and "unexpected" reports**: behaviour nobody can yet explain.
- **Changelog entries with no benchmark**: a new default or a new code path whose effect nobody has measured.
- **Experimental flags**: options marked experimental are features their authors haven't measured widely.

## Your own measurements and samples

- **Profile or measure something new**: a recent release on available hardware, with a standard tool. The first
  measurement of anything new tends to contain a surprise; write each one down.
- **Run the thing under unusual settings**: extreme parameters, unusual inputs, the settings a new feature
  exposes (for a model: sampling parameters, odd prompts). Look for behaviour that changes when it shouldn't, or doesn't when it should.
- **Discrepancies**: a number that differs from the published one, two tools that disagree, two runs that should
  match and don't. Each is a question.
- **Your own logs** from past work: warnings ignored, anomalies set aside, slow steps nobody looked into.

## Forums and practitioner writing

- Wherever practitioners in the field post findings before papers: project discussion boards, mailing lists,
  engineering blogs, conference talk slides; for ML interpretability, LessWrong and the Alignment Forum.
- Look for **replications that failed**, **anecdotes without measurements**, and **questions asked and never
  answered**.

## Papers, used carefully

Papers are a weaker source of new ideas (everyone reads them) but a good source of observations to re-test:

- a result measured on hardware, models or scales that have since changed;
- an assumption stated in the setup that recent releases break;
- a negative result that may no longer hold.

Mark these `origin: paper` so their survival rate can be compared with the others over time.
