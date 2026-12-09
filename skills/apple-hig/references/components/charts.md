# Charts

From HIG → Components → Charts, read 2026-12-04, paraphrased.

A good chart brings out a few key facts in a dataset so people can draw
conclusions and decide. Typical uses: checking how weather will affect plans,
reading past stock performance, tracking fitness progress.

## Anatomy

- **Mark:** the visual form of one data value. You supply one or more
  **series** of values and each value becomes a mark. The mark type (bar,
  line, point and so on) decides the chart style.
- **Plotting** is drawing values as marks; the **plot area** is the region
  that holds them.
- **Scale:** maps data values (numbers, dates, categories) to visual
  properties such as position, colour or height. A bar might use height for
  magnitude and horizontal position for time.
- **Axis:** a frame of reference for a variable (time, amount, category).
  Many charts have one horizontal and one vertical axis along the plot
  area's edges.
- **Ticks:** reference points along an axis that mark important values (for
  example 0, 50 %, 100 %). **Grid lines** extend from ticks across the plot
  area so people can estimate values of marks far from an axis.
- **Descriptive content:** labels (for axes, grid lines, ticks, marks),
  accessibility labels, titles, subtitles and annotations.
- **Legend:** explains properties not tied to position, such as colour or
  shape used to tell categories apart.

## Marks

Pick the mark type from the message you want to convey.

| Mark | Good for |
|---|---|
| Bar | Comparing categories; parts of a whole; values over time where each value is a total (steps per day) |
| Line | Change over time within one series; the slope shows size of change and overall trend |
| Point | Individual values as distinct marks; relationship between two properties; spotting outliers and clusters |

- **Combine mark types when it adds clarity:** for example points on top of a
  line, so people see the trend and the individual readings together.

## Axes

- **Fixed or dynamic range, by meaning.** A fixed range never changes its
  bounds; use it when the minimum and maximum mean something for every
  possible value (battery charge is always 0–100 %). A dynamic range follows
  the data so marks fill the plot area; use it when values vary widely
  (Health's Steps chart rescales so the biggest day nears the top).
- **Choose the lower bound by mark type and use.** Bars generally want a zero
  baseline so heights can be compared by eye. But forcing zero can hide real
  differences that sit far from zero: a heart-rate chart from 0 would flatten
  the gap between resting and active readings.
- **Use familiar tick sequences:** 0, 5, 10 reads instantly; 1, 6, 11 has the
  same step but makes people stop and work it out.
- **Tune grid-line and label density to the task.** Too many grid lines
  swamp the data; too few make values hard to estimate. Weigh the chart's
  context, its interactions and what people do with it. If people can
  inspect points directly, use fewer grid lines and lighter label colours so
  the data stays dominant.

## Descriptive content

- **Say what the chart is for before people look at it.** Informative titles
  and labels give context up front. This matters most for VoiceOver users and
  people with some cognitive disabilities, who rely on the description to
  decide whether to explore further.
- **Summarise the main message.** Give the headline so people needn't read
  the detail (Weather states the next hour's rain in a title and subtitle
  above the chart).

## Best practices

- **Consistent visual hierarchy:** data most prominent; axes and
  descriptions provide context without competing.
- **In tight spaces, give the plot area maximum width.** Keep vertical-axis
  labels as short as clarity allows. Move units into the title, and put a
  long axis label (such as a category name) inside the plot area if it hides
  nothing important.
- **Make every chart accessible.** Like any infographic, a chart must work for
  everyone however they perceive content. Support VoiceOver with labels, and
  consider Audio Graphs (VoiceOver plays tones tracing the values and trend,
  plus text summaries).
- **Allow interaction where useful, but never hide critical information
  behind it.** Stocks shows the line for the chosen period (1 day, 3 months,
  5 years); dragging a vertical indicator reveals the value at a moment, as
  an extra.
- **Make interaction easy for everyone.** Marks are often too small to hit
  with a pointer or finger. Consider making the whole plot area the hit
  target, so people scrub across it to read values.
- **Support keyboard, Full Keyboard Access and Switch Control navigation.**
  By default these visit elements in a flat linear order (often data-file
  order). Two ways to improve it:
  1. Use accessibility APIs to define a logical, predictable path, such as
     moving along the X axis rather than jumping about.
  2. For very large datasets, let focus move between **subsets** of values
     instead of every point.
  Both also improve VoiceOver, even for non-interactive charts.
- **Make important changes noticeable.** If marks or axes change unseen,
  people misread the chart. Animation helps, but also signal changes in
  other ways for VoiceOver users and people with animations turned off
  (post accessibility notifications; on Mac, `NSAccessibility.Notification`).
- **Align the chart with surrounding UI.** Line its leading edge up with
  other views. To keep that edge clean, put each vertical grid line's label
  on its trailing side, or move the Y axis to the trailing side so tick
  labels don't stick out past the leading edge. If a label looks orphaned,
  anchor it to its grid line with a tick.

## Colour

- **Never rely on colour alone** to separate data or convey essential
  information. Add shapes or patterns too (Health uses two point shapes for
  the two blood-pressure readings, as well as colour).
- **Separate adjacent areas of colour.** In stacked bars, where each segment
  has its own colour, thin separators between segments help people tell them
  apart.
- Otherwise colour serves clarity, brand and continuity as anywhere else; see
  the colour and inclusion references.

## Enhancing accessibility

Swift Charts gives a default Audio Graphs implementation and a default
accessibility element per mark (or mark group). A custom-drawn chart must
supply the equivalent itself.

- **Give Audio Graphs (or your own overview) a title and summary.** Without
  Audio Graphs you must describe the chart's structure and purpose yourself:
  its type (bar, line), what each axis represents, and the axis bounds.
- **A chart needs more than one label.** Unlike an image, it usually needs a
  label per important or interactive element. Decide whether to describe each
  mark or groups of marks based on the chart's purpose and density. A single
  high-level label suits a small chart used as a button that opens the full
  one.
- **Labels should serve the chart's purpose.** Maps' cycling elevation chart
  describes elevation change over stretches of route, since the point is the
  terrain overall. Health labels every Steps bar, since the point is each
  period's exact count.
- **Writing chart labels:**
  - Clear and complete: a bare value is rarely enough; add context such as
    date or location, but don't repeat what the overview or axis name
    already gives. Context first, then the detail.
  - No subjective words ("rapidly", "gradually", "almost"); state actual
    values and let people interpret.
  - Avoid ambiguous formats and abbreviations: "June 6", not "6/6"; "60
    minutes" or "60 meters", not "60m".
  - Describe what elements represent, not how they look (name the series,
    not "the red line").
  - Refer to axes in a consistent order across the app (for example X
    first).
- **Hide visible axis and tick labels from assistive technology.** They help
  sighted estimation; VoiceOver users get values and trends from the mark
  labels and Audio Graphs.

## macOS

No extra macOS-specific guidance; everything above applies.

## Other platforms, briefly

- **watchOS:** avoid complex chart interaction; favour glanceable
  information and simple interactions, and leave detail to the companion
  app.
