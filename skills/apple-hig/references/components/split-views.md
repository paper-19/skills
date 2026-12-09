# Split views

From HIG → Components → Split views, read 2026-12-04, paraphrased.

A split view manages adjacent panes, each holding anything from tables and
collections to images and custom views. Usually it shows several levels of
the app's hierarchy at once: selecting in the primary pane shows contents in
the secondary pane, and optionally a tertiary pane shows further detail. A
common form is a navigation sidebar in the leading pane. Less often, panes
hold supporting functionality around a main view, as Keynote on the Mac does
with its slide navigator, presenter notes and inspector around the canvas.

## Best practices

- **Keep the current selection highlighted in every pane that leads to the
  detail.** It shows how the panes relate and keeps people oriented.
- **Consider drag and drop between panes,** so people can move content from
  one part of the hierarchy to another.

## macOS

- **Panes can be arranged vertically, horizontally, or both.** Dividers
  between panes can be dragged to resize them.
- **Set sensible minimum and maximum pane sizes.** Keep the divider visible:
  if a pane gets too small the divider seems to vanish and becomes hard to
  grab.
- **Let people hide a pane when it helps,** for example to give an editing
  area more room or fewer distractions (Keynote can hide the navigator and
  presenter notes).
- **Offer more than one way to bring a hidden pane back:** for example a
  toolbar button and a menu command with a keyboard shortcut.
- **Prefer the thin divider style.** It's **1 pt wide**, leaving maximum room
  for content while staying usable. Use a thicker style only for a specific
  reason, such as table rows with strong lines on both sides that would make
  a thin divider hard to see.

## Other platforms, briefly

- **iOS:** use split views in regular-width environments; compact widths
  can't show several panes legibly.
- **iPadOS:** two or three vertical panes; design for narrow, compact and
  intermediate widths and keep navigation between panes logical.
- **tvOS:** good for filtering; default split is one third primary, two
  thirds secondary (half-and-half also possible); one title above the whole
  split view.
- **visionOS:** prefer a split view to a new window for supplementary
  information; use a sheet for a short task.
- **watchOS:** shows the list or the detail full screen; open on the most
  relevant detail; multiple detail pages go in a vertical tab view.
