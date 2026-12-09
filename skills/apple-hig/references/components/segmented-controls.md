# Segmented controls

From HIG → Components → Segmented controls, read 2026-12-04, paraphrased.

A segmented control is a row of two or more segments, each acting as a
button. Segments are usually equal width and hold text or images, optionally
with text labels beneath each segment or the whole control.

A segmented control can work in three ways:

| Mode | Example |
|---|---|
| Single choice | Keynote's text alignment |
| Multiple choice (**macOS only**) | Keynote's bold / italic / underline |
| Momentary actions, no selection state | Mail's Reply, Reply All, Forward |

Keynote's toolbar also uses one to show and hide editing panes. AppKit:
`NSSegmentedControl`, `SwitchTracking.momentary`.

## Best practices

- **Use it for closely related choices affecting an object, state or view:**
  attributes in an inspector, or actions on the current view in a toolbar.
- **Use it when grouping or visible selection state matters.** Unlike other
  button styles, it stays grouped at any size or location, and selection is
  readable at a glance.
- **Don't mix behaviours in one control.** No action segments in a selection
  control, and no selection state in an action control.
- **Limit segments:** about **5–7 at most in a wide interface**, about 5 on
  iPhone. More is hard to parse and slow to navigate.
- **Keep segments equal width,** and icon and title widths consistent where
  possible.

## Content

- **Text or images, not both,** in a single control.
- **Similar-sized content in each segment,** so some aren't full and others
  empty.
- **Labels are nouns or noun phrases** in title-style capitalisation. A
  control with text labels needs no introductory text.

## macOS

- **Consider introductory text** to explain the control's purpose. If
  segments use symbols or icons, you can add a label under each one. If the
  app uses tooltips, **give every segment a tooltip**.
- **Use a tab view, not a segmented control, for switching views in the main
  window area.** A tab view looks like a box joined to a segmented control.
  Segmented view switching suits toolbars and inspector panes.
- **Consider spring loading:** on a Magic Trackpad, people drag items over a
  segment and force click to activate it without dropping, then keep
  dragging.

## Other platforms, briefly

- **iOS, iPadOS:** good for switching closely related subviews; use a tab bar
  for separate app sections.
- **tvOS:** prefer a split view for content filtering; keep other focusable
  items away, since focus selects segments.
- **visionOS:** icon segments show your descriptive text as a tooltip on
  gaze.
- Not supported in watchOS.
