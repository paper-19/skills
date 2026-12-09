# Context menus

From HIG → Components → Context menus, read 2026-12-04, paraphrased.

A context menu offers commands that relate directly to an item without
cluttering the interface. It is hidden until summoned, so people may not
know it exists. On a Mac people open it with Control-click or a secondary
click on a trackpad or mouse; on touch platforms, with touch and hold.

## Best practices

- **Include only what's relevant here and now.** It's for the commands
  people most likely need for this item, not for advanced or rare ones.
  Mail's message menu has reply and move, not mailbox management.
- **Keep it short;** long menus are hard to scan and scroll.
- **Be consistent:** if some items have context menus and similar ones don't,
  people can't predict where the feature works and may think something is
  broken.
- **Everything in a context menu must also exist in the main interface.** On
  macOS the menu bar lists every command, including all context-menu ones.
- **One level of submenu at most,** with a title that predicts its contents.
- **Hide unavailable items rather than dimming them.** A context menu shows
  only what applies. Exception on macOS: Cut, Copy and Paste may appear
  dimmed when they don't apply.
- **Put the most used items nearest the pointer.** The menu may open above
  or below the content, so the order may need to flip to match.
- **Don't show keyboard shortcuts in context menus;** show them in the main
  menus. The context menu is already the shortcut.
- **Group with separators,** generally no more than about **three groups**.
- **Destructive items (Delete, Remove) go last** and are marked destructive
  (the system can draw them red). Apple states this for iOS, iPadOS and
  visionOS.

## Content

- **Usually no title.** Each item needs a short label that says what it does.
- **Add a title only when it clarifies the effect,** for example the number
  of selected items a command will affect.
- **Use the system's familiar icons** for common actions such as Copy, Share
  and Delete, the same everywhere in the app.

## macOS

- On the Mac it's often called a **contextual menu**. The rules above apply
  in full; the menu bar remains the complete list of commands.

## Other platforms, briefly

- **iOS, iPadOS:** offer a context menu or an edit menu for an item, not
  both. Context menus can show a content preview, which should match the
  item's shape so the animation looks right. iPadOS can use one to create new
  objects in empty space.
- **visionOS:** a context menu can replace a panel or inspector for common
  actions; keep it shorter than the window.
- Not supported in watchOS.

## Applying it to a desktop data app (suggestions, not the HIG)

- **Right-click on list rows, library items, bookmarks and chart markers**
  should all behave the same way, and every item must also be reachable from
  the menu bar.
