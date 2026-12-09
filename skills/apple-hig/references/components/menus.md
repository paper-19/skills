# Menus

From HIG → Components → Menus, read 2026-12-04, paraphrased.

A menu shows its options when opened, which makes it a compact way to offer
commands. People already know how menus work and expect yours to behave the
same: each item is a command, option or state that affects the current
selection or context. These rules cover every kind of menu: pop-up and
pull-down buttons, context menus and, on macOS, menu bar menus (which hold
all of an app's commands).

## Labels

A label says what the item does, may carry a symbol if it helps, and in apps
shows the item's keyboard shortcut if it has one.

- **Clear and brief.** Items that perform an action start with a verb or verb
  phrase: View, Close, Select.
- **Title-style capitalisation:** capitalise every word except articles,
  coordinating conjunctions and short prepositions; always capitalise the
  last word.
- **Drop articles** (a, an, the). "View Settings", not "View the Settings".
- **Dim unavailable items;** they don't respond. If every item in a menu is
  unavailable, the menu itself must still open so people can see what's
  there.
- **End with an ellipsis (…)** when the command needs more input or choices
  before it can finish, usually in another view.

## Icons

- **Use the standard icons for common actions** such as Share, Print and
  Search.
- **Use icons sparingly and on purpose:** for the main actions and key
  features, file-system locations, connected devices, visual ideas such as
  rotate or flip, and user content such as folders and documents. No icon if
  none clearly fits.
- **All or nothing within a group:** give every item in a group an icon, or
  none.

## Organisation

- **Most important or frequent items first;** people scan from the top.
- **Group related items** (Copy, Cut, Paste) and separate groups with a
  separator (a line or a small gap).
- **Keep related commands together even when importance differs;** Paste and
  Match Style belongs with Paste even though it's used less.
- **Watch the length.** A long menu costs attention and hides commands. Split
  it into several menus or use a submenu. Exception: user-defined or dynamic
  menus such as History or Bookmarks may be long and may scroll.

## Submenus

A submenu item shows a chevron after its label and opens a subordinate list
that otherwise behaves like a menu.

- **Use sparingly;** each one adds complexity and hides its items.
- **A good trigger:** the same term in more than two items of one group.
  Replace Sort by Date, Sort by Score, Sort by Time with a "Sort by" submenu
  holding Date, Score, Time; reuse the shared term in the parent label.
- **One level deep,** and if a submenu passes about **five items**, consider
  a separate menu.
- **Keep the submenu item openable** even if all its children are
  unavailable.
- **Use a submenu instead of indenting items;** indentation is non-standard
  and doesn't express the relationship.

## Toggled items

One item can show and change an on/off state instead of two separate items.

- **A label that changes with state:** Show Map becomes Hide Map.
- **Add a verb if the label is ambiguous:** "HDR On" could be a state; "Turn
  HDR On" is clearly an action.
- **Or show both items** when seeing both helps; only the applicable one is
  enabled.
- **Checkmarks for attributes in effect,** as in Format → Font, are easy to
  scan.
- **Offer one item that clears several toggles,** such as Plain to remove all
  text styles.

## In-game menus

Navigate them with the platform's usual interactions and keep text and
targets legible and large enough on every screen size.

## macOS

- No extra considerations beyond the rules above. As in visionOS, an open
  menu may extend beyond its window's edges.

## Other platforms, briefly

- **iOS, iPadOS:** three layouts. Small: a top row of four icon-only items,
  then a list (for tight groups such as Bold, Italic, Underline,
  Strikethrough). Medium: a top row of three items with icon and short label,
  then a list (for three key actions). Large (default): a plain list.
- **visionOS:** small or large layouts; place menus near the content they
  control; prefer the subtle breakthrough effect over 3D content.

## Applying it to a desktop data app (suggestions, not the HIG)

- **Mutually exclusive choices** (a mode, a unit, a scale) read well as a
  submenu with checkmarks rather than a flat list of toggles.
- **Dynamic lists** (recent items, bookmarks) may be long and scroll.
