# Edit menus

From HIG → Components → Edit menus, read 2026-12-04, paraphrased.

An edit menu changes the current selection and offers related commands such
as Copy, Select, Translate and Look Up. It applies to any selectable content,
not just text: images, files, contact cards, charts, map locations.

How it appears differs by platform:
- **macOS:** editing commands appear in a context menu during an editing
  task, and always in the menu bar's Edit menu (see the menu bar reference
  for that menu's order).
- **iOS:** a compact horizontal strip after touch and hold or double-tap,
  expandable through a trailing chevron into a context menu.
- **iPadOS:** the horizontal strip for touch, a context menu straight away
  for keyboard or pointer.
- **visionOS:** a horizontal bar after pinch and hold, or a context menu.
- tvOS and watchOS have none.

## Best practices

- **Use the system edit menu.** A custom menu with the same commands is
  redundant and confusing. The standard command set is
  `UIResponderStandardEditActions`.
- **Reveal it with the interactions people already know:** secondary click
  on a Mac, touch and hold on touch screens. No custom gestures for a
  standard task.
- **Show only what applies.** Remove or dim commands that need a selection
  when nothing is selected, and hide Paste when the pasteboard is empty.
- **Put custom commands beside related system ones,** for example custom
  formatting after the system formatting commands. Don't add too many.
- **Let people select and copy non-editable text** where useful, such as
  captions or status text. Content text yes, control labels no.
- **Support undo and redo.** Menu commands run without confirmation, so undo
  is the safety net.
- **Don't duplicate edit commands with separate controls.** People reach for
  the Edit menu or standard shortcuts; extra buttons waste space better used
  for less familiar actions.
- **Distinguish kinds of deletion where needed:** Delete behaves like the
  Delete key, while Cut copies to the pasteboard first.

## Content

- **Short labels for custom commands:** a verb or short verb phrase.

## macOS

- Editing commands live in both the contextual menu and the Edit menu in
  the menu bar; keep them in sync and in the standard order.

## Other platforms, briefly

- **iOS, iPadOS:** make the menu work in both the horizontal and vertical
  styles. You can move it (not reshape it) so it doesn't cover important
  content.

## Applying it to a desktop data app (suggestions, not the HIG)

- **Copy should work on readouts:** values, status text and log rows should
  be selectable and copyable via ⌘C, even when not editable.
