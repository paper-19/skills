# Searching for prior work

Where an idea has already been done depends on what kind of idea it is. Search every place that applies; a paper
search alone misses most of what kills systems and tooling ideas.

## Where to look

| Kind of idea | Look first | Then |
|---|---|---|
| A method, model or training result | arXiv, Semantic Scholar, OpenReview (ICLR, NeurIPS, ICML, workshops) | Lab blogs, GitHub repos with the paper's name |
| A measurement or empirical finding | arXiv, Semantic Scholar, lab and practitioner blogs | Practitioner forums (for ML interpretability: LessWrong, Alignment Forum), model cards |
| A systems or tooling change | GitHub issues and pull requests of the projects it would live in, release notes | Docs, design docs and RFCs, arXiv (systems venues: OSDI, SOSP, ASPLOS, MLSys, EuroSys) |
| Anything about a recent model or release | The release post, model card and technical report | Issues on the repos that serve it, forum threads |
| Outside ML and systems | The field's own index: ACM Digital Library, IEEE Xplore, DBLP, PubMed, Google Scholar | Its main venues' proceedings, standards bodies, practitioner forums |

## Papers

- **arXiv listing search** (arxiv.org/search, or `export.arxiv.org/api/query?search_query=...`): use field
  prefixes, `ti:` for title, `abs:` for abstract, and sort by submission date for recent work.
- **Semantic Scholar** (`api.semanticscholar.org/graph/v1/paper/search?query=...`): broader than arXiv; follow
  citations forward from the closest paper ("papers citing X") to find work that built on it.
- **Google Scholar** via web search, for venue papers not on arXiv.
- **OpenReview** for submissions under review and their reviews, which often name the closest prior work.
- **Citation chasing.** The related-work section of the closest paper is the fastest way to find the rest. Read it
  (`sources.py read REF --grep 'related work|prior work'`).

## Code and releases

With the GitHub CLI (`gh`) installed and signed in:

```sh
gh search issues "<terms>" --repo <owner>/<repo> --limit 30          # issues and pull requests in one project
gh search prs "<terms>" --repo <owner>/<repo> --merged                # already merged?
gh search issues "<terms>" --limit 30                                 # across GitHub
gh search repos "<terms>" --sort updated --limit 20                   # standalone implementations
gh search code "<identifier or flag name>" --repo <owner>/<repo>      # is it already in the code?
gh release list --repo <owner>/<repo> --limit 20                      # then: gh release view <tag> --repo ...
```

Without `gh`, the web search with `site:github.com`, or the GitHub REST search API, does the same. Read a
promising issue in full with `sources.py read <issue URL>`: the decision is often in the comments, not the title.

Release notes and changelogs say when a feature shipped; docs say whether it is supported. Search the project's
docs site for the flag or option name, not only the concept.

## Phrasing queries

- **Search by claim, not by topic.** "Does X degrade Y under Z" finds the paper that measured it; "X" finds a
  survey.
- **At least three phrasings per claim**: the idea's own words, the mechanism's standard name, and the words
  another community uses for the same thing (compilers and ML systems, interpretability and neuroscience,
  scheduling and operating systems often name the same idea differently).
- **Name the setting.** Many ideas are open only in one setting: a model family, a scale, a hardware generation.
  Include it, and search once without it.
- **Search the negative.** "X does not help", "limitations of X", "X fails": papers that tried and failed are
  prior work too, and they decide whether an idea is worth repeating.
- **Search recent work explicitly.** Add the current and previous year, or sort by date. A model's memory of the
  literature stops months before today, and the most dangerous overlap is the newest.

## What counts as the deciding part

For each source that threatens the idea, find the passage that settles it and record it:

- For `taken`: the result itself, in the setting of the question. A method section that describes the idea but
  measures something else is not `taken`.
- For `partly-covered`: which part it answers, and which it doesn't. The part it doesn't answer goes in "What's left".
- For an issue or pull request: whether it was merged, closed unmerged, or left open, and why (often in the last
  comments).

`sources.py read REF --grep '<terms>' --context 2` prints the matching paragraphs with their surroundings. Read the
method and evaluation setup as well when the question depends on how something was measured.
