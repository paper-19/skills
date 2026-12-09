# Lists and tables

From HIG → Components → Lists and tables, read 2026-12-04, paraphrased.

Lists and tables show data as rows in one or more columns. They can express
groups or hierarchy and support selecting, adding, deleting and reordering.
Many apps use lists to structure navigation (Mail on the Mac puts a table
inside a split view). Productivity apps use multicolumn tables with sortable
columns for the attributes of complex data.

## Best practices

- **Prefer lists and tables for text.** Rows make text easy to scan. For
  items of very different sizes, or many images, use a collection.
- **Allow editing where it makes sense.** People like being able to reorder
  even when they can't add or remove.
- **Give selection feedback that fits the outcome.**
  - A table used to navigate a hierarchy keeps the selected row
    **persistently highlighted** so the path stays clear.
  - A table of options highlights a row only **briefly**, then marks it (for
    example with a checkmark).

## Content

- **Keep row text short** to limit truncation and wrapping. For long items,
  list titles only and show the content in a detail view.
- **Protect readability when text gets clipped.** In narrow or resizable
  tables, a **middle ellipsis** often works best because it keeps both the
  start and end of the text.
- **Column headings:** nouns or short noun phrases, title-style
  capitalisation, no ending punctuation. A single-column table without a
  heading needs a label or header to give context.

## Style

- **Pick a table or list style that suits the data and platform.** On macOS
  the **bordered style with alternating row backgrounds** makes large tables
  easier to use.
- **Pick a row style that fits the information,** for example a small image
  at the leading end followed by a short label.

## macOS

- **Sort by clicking a column heading** where useful. Clicking the heading of
  the already-sorted column reverses the order.
- **Let people resize columns.** Data widths vary; resizing lets people focus
  on certain columns or reveal clipped values.
- **Consider alternating row colours in multicolumn tables,** which help
  people follow a row across, especially in wide tables.
- **Use an outline view for hierarchical data.** It looks like a table but has
  disclosure triangles for nested levels (folders and their contents).

## Other platforms, briefly

- **iOS, iPadOS, visionOS:** an info (detail disclosure) button only reveals
  more about a row; drilling in uses a disclosure indicator. Don't combine a
  section index with trailing row controls, since both sit on the trailing
  edge.
- **tvOS:** focused rows grow and may round their corners; make neighbouring
  images look right and don't mask corners yourself.
- **watchOS:** keep lists short where possible but show everything people
  expect; keep detail views short to allow vertical paging between them.
