# Pull-down buttons

From HIG → Components → Pull-down buttons, read 2026-12-04, paraphrased.

A pull-down button opens a menu of items or actions tied to the button's
purpose. Choosing an item closes the menu and performs the action.

## Best practices

- **Offer commands that refine the button's action.** The menu lets people
  pick a target or variant without extra buttons. Examples: an Add button
  whose menu chooses what to add; a Sort button whose menu chooses the sort
  key; a Back button whose menu jumps to a specific earlier location.
- **For mutually exclusive non-command choices, use a pop-up button.**
- **Don't hide all of a view's actions in one pull-down.** Primary actions
  must be visible without opening anything.
- **Balance length:** at least **three items** makes opening it worthwhile.
  With one or two, use plain buttons for actions or toggles for choices. Too
  many items slow people down.
- **Title the menu only if it adds meaning;** the button and clear items
  usually give enough context.
- **Mark destructive items and confirm them.** Menus show destructive items
  in red; choosing one should bring up a confirmation (an action sheet on
  iOS, a popover on iPadOS) away from the menu, so it can't be confirmed by
  accident.
- **Add an icon after an item's label only when it clarifies meaning;** SF
  Symbols stay aligned with text at every size.

## macOS

- No extra considerations; the rules above apply in full.

## Other platforms, briefly

- **iOS, iPadOS:** a pull-down menu can also open from a gesture on a button
  (touch and hold on Safari's Tabs button). A More (ellipsis) pull-down saves
  space but hurts discoverability, because the icon says little about its
  contents.
- Not supported in tvOS or watchOS.

## Applying it to a desktop data app (suggestions, not the HIG)

- **An Add button with a menu** (Add Item, Add Bookmark, Add Marker) is a
  good use; "Sort by" on a list is another.
