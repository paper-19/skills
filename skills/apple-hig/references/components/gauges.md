# Gauges

From HIG → Components → Gauges, read 2026-12-04, paraphrased.

A gauge shows a numeric value within a range, and can add context about the
range itself: a temperature gauge might label the high and low and show a
colour spectrum reinforcing the change.

## Anatomy

- **Path:** circular or linear, representing the range; the current value
  maps to a point on it.
- **Standard style:** an indicator marks the current value's position.
- **Capacity style:** a fill runs along the path and stops at the value.
- **Accessory variant:** circular and linear, standard and capacity, styled
  like watchOS complications (for widgets and similar).
- macOS also has **level indicators**, some looking like gauges (below).

## Best practices

- **Write short labels for the current value and both ends of the range.**
  Not every style shows them all, but VoiceOver reads the visible labels so
  people can understand the gauge without seeing it.
- **Consider a gradient fill that expresses meaning,** such as red to blue for
  hot to cold.

## macOS

macOS adds the **level indicator**, which shows a value within a range in one
of three styles: **capacity**, **rating** or, rarely, **relevance**.

Capacity comes in two forms:

| Form | Appearance |
|---|---|
| Continuous | Translucent horizontal track filled by a solid bar up to the value |
| Discrete | Row of separate, equal rectangular segments, one per unit of capacity; segments fill wholly, never partly |

- **Use continuous for large ranges;** many discrete segments become too
  small to be useful.
- **Change the fill colour to flag significant parts of the range.** Default
  fill is **green** for both forms. You can recolour the whole indicator when
  the value hits a threshold (very low, very high, just past halfway), or use
  the **tiered** state to show several colours in sequence within one
  indicator.
- **Rating style:** for ranking something; see rating indicators.
- **Relevance style:** a shaded horizontal bar, for example showing how
  relevant each search result is when sorting or comparing. Rarely used.

## Other platforms, briefly

No extra guidance for iOS, iPadOS, visionOS or watchOS. Not supported in
tvOS.
