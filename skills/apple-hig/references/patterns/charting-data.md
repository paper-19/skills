# Charting data

From HIG → Patterns → Charting data, read 2026-12-04, paraphrased.

A chart lets people take in complex information without reading much text,
and adds visual character to an interface. It can be a small glanceable
graphic or a rich, explorable centrepiece. Typical jobs:

- analysing trends from past or predicted values;
- showing the current state of a process, system or quantity that changes
  over time;
- comparing items, or one item at different times, across categories.

**Not every dataset needs a chart.** If people only need the values, not
insight into them, a scrollable, searchable, sortable list or table may
serve better. (Chart components themselves are covered under Components →
Charts.)

## Best practices

- **Chart only what deserves attention.** Charts draw the eye, so use that
  prominence to say clearly what people can learn from data they care about.
- **Keep it simple; let people ask for more.** Packing in data overwhelms
  and hides the relationships you meant to show. Reveal detail gradually:
  let people choose levels of detail or subsets, or offer a series of
  versions that each add functionality, so people learn as they go.
- **Make every chart accessible.** Besides the visible descriptions, give
  accessibility labels for values and components, and accessibility
  elements that let people move through and interact with the chart.

## Designing effective charts

- **Prefer common chart types** (bar, line). People already know how to
  read them.
- **Teach novel charts.** If you present data in an unfamiliar way, show
  people how to read it, for example by animating each element in turn and
  mapping it to what it measures (as Activity introduces its rings).
- **Look at the data from several levels.** Macro: totals and averages
  worth summarising. Middle: useful subsets. Individual points: specific
  values worth highlighting. Surfacing these invites exploration.
- **Add descriptive text.** Titles, subtitles and annotations stress what
  matters and point to actionable takeaways. A short headline or summary
  ("Chance of light rain in the next hour", as Weather does) gives the gist
  at a glance. It helps accessibility but **does not replace accessibility
  labels.**
- **Size the chart to its job.** Big enough to read labels and annotations
  comfortably and to leave room for interaction such as changing scope. A
  small chart suits a glanceable snapshot or a preview that opens a larger
  version elsewhere.
- **Be consistent across charts with similar purposes.** Different types or
  styles imply the charts are unrelated; a shared visual approach lets
  people reuse what they learnt. Vary type or style only to highlight a
  meaningful difference.
- **Keep continuity when several charts show the same data.** Use one chart
  type and the same colours, marks, annotations, layout and wording, so a
  compact chart and its expanded view read as the same dataset (as Health
  Trends does).

## Platform considerations

No extra considerations for any platform, macOS included.

## Applying it to a desktop data app (suggestions, not the HIG)

- **When the main view is a chart,** keep its colour maps, axes and
  annotation style identical wherever the same data appears (thumbnail,
  main view, exports).
- **Headline text** (for example the current value and its status) can
  summarise the chart, but each readout still needs its own accessibility
  label.
- **Lists of items, records or logs** belong in tables, not charts.
