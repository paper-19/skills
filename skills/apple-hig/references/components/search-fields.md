# Search fields

From HIG → Components → Search fields, read 2026-12-04, paraphrased.

A search field is an editable text field with a Search icon, a Clear button
and placeholder text, for finding terms within a collection of content. A
scope bar and tokens can narrow the search. Where search lives depends on the
platform and the app's design.

## Best practices

- **Use placeholder text to say what can be searched,** reinforcing the
  scope or the kinds of content covered.
- **Search as people type** where possible; continuously refined results feel
  responsive.
- **Consider suggestions:** recent searches before typing, predictive
  suggestions while typing.
- **Simplify results:** most relevant first, and consider grouping them into
  categories.
- **Consider letting people filter results,** for example with a scope bar in
  the results area.

## Scope bars and tokens

- A **scope bar** filters or adjusts a search's scope.
- A **token** is a search term drawn as a single selectable, editable unit
  that filters the other terms.

- **Use a scope bar for clearly defined categories,** moving from broad to
  narrow (Mail: all mailboxes → current mailbox).
- **Default to the broader scope** and let people narrow it; the broad view
  gives context.
- **Use tokens for common terms or items,** such as a specific contact, or a
  kind of attachment. On macOS the related component is the token field.
- **Pair tokens with suggestions,** since people won't know which tokens
  exist otherwise.

## macOS (and iPadOS)

Placement and behaviour are much the same on Mac and iPad; keep them
consistent if the app runs on both.

- **The default home is the trailing side of the toolbar.** It suits split
  views searching across columns (Mail, Notes, Voice Memos): people browse
  results while the selection stays visible in the detail view. It also
  suits search whose results show in the detail view (Freeform filters its
  boards this way).
- **Put search at the top of the sidebar when it filters the sidebar** or
  its navigation. Settings does this to reach deeply nested sections; it
  keeps a clear split between the filtered sidebar and the detail view.
- **Make search its own sidebar item or tab for discovery-heavy apps,** where
  suggestions, categories and recent searches need room (Music, TV). It also
  stays reachable from every section.
- **In a dedicated search area, focus the field immediately** on arrival
  (except on iPad with only a virtual keyboard, which would cover the view).
- **Plan for window resizing:** the field resizes with the window; in compact
  widths keep search where it's most useful, such as above the content list.

## Other platforms, briefly

- **iOS:** search can be a tab (a standard landing page for exploration, or a
  button style that opens the keyboard at once), in a toolbar (bottom
  preferred when there's room, top when bottom content matters) or inline
  above the list it filters, possibly pinned on scroll.
- **tvOS:** a dedicated keyboard screen with results below; offer popular,
  contextual and recent suggestions to reduce typing.
- **watchOS:** tapping opens full-screen text input until Cancel or Search.

## Applying it to a desktop data app (suggestions, not the HIG)

- **Toolbar search on the trailing edge** for global search of items,
  bookmarks and files; **sidebar-top search** to filter a long list.
- **Filter live as people type,** and use tokens for things like type or
  tag so they become removable filters.
