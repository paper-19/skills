# Outline views

From HIG → Components → Outline views, read 2026-12-04, paraphrased.

An outline view shows hierarchical data in a scrolling list of cells laid out
in columns and rows. At least one column holds the primary hierarchy (parent
containers and their children); extra columns can show supporting attributes
such as size or modification date. Parents have disclosure triangles that
expand to show their children. The Finder's list view is the classic example.
macOS only.

## Best practices

- **Good for text content,** often in the leading pane of a split view with
  related content opposite.
- **Use a table for data that isn't hierarchical.**
- **Show the hierarchy in the first column only.** Other columns hold
  attributes of the items in that column.
- **Column headings:** nouns or short noun phrases, title-style
  capitalisation, no punctuation (in particular no trailing colon). Always
  provide headings in a multicolumn outline view; a single-column one without
  a heading needs a label or other context.
- **Consider click-to-sort on column headings.** Clicking sorts ascending or
  descending by that column; secondary sorting on other columns can happen
  behind the scenes. Sorting by the primary column sorts **within each level**
  (top-level folders, then each folder's contents). Clicking an already-sorted
  heading reverses the order.
- **Let people resize columns** to reveal data wider than the column.
- **Make expanding and collapsing easy.** Clicking a triangle expands only
  that item; **Option-click expands it and all its descendants**.
- **Remember expansion state.** Store which levels people opened and restore
  them next time, so they needn't navigate back.
- **Consider alternating row colours** in multicolumn outline views, to help
  people follow rows across wide layouts.
- **Allow editing where it makes sense.** People expect a single click on an
  editable cell to edit it; a double click can do something else (a file list
  might rename on single click and open on double click). Reordering, adding
  and removing rows can also be offered.
- **Truncate with a middle ellipsis rather than clipping,** keeping the start
  and end of the text recognisable.
- **Offer a search field for long outlines.** Windows built around an outline
  view often put one in the toolbar.

## Platforms

Not supported in iOS, iPadOS, tvOS, visionOS or watchOS.
