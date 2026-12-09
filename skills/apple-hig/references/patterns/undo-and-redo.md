# Undo and redo

From HIG → Patterns → Undo and redo, read 2026-12-04, paraphrased.

Undo and redo let people reverse many kinds of action, which also makes it
safe to explore and experiment while learning. People often press undo
repeatedly until something visibly changes, and may not remember which
action an undo targets. That leads to unintended changes. Help people
**predict** each outcome and **see** each result.

## Best practices

- **Make the outcome predictable.** Label menu items with what will happen:
  "Undo Typing", "Redo Bold".
- **Show the result.** If the undone action affected something now off
  screen, bring it into view and highlight it (for example scroll back to a
  restored paragraph). Otherwise people think nothing happened and repeat
  the undo.
- **Allow many undos.** Don't impose needless limits. People expect to undo
  everything since a logical milestone such as opening or saving the
  document.
- **Consider reverting several changes at once.** Group related small steps
  (repeated nudges to one property) into a single undo, and consider a way
  to revert everything since opening or the last save.
- **Add undo/redo buttons only when necessary.** People expect the Edit
  menu and keyboard shortcuts on the Mac. If dedicated buttons really are
  needed, use the standard system symbols and put them in a toolbar.

## macOS

- **Put Undo and Redo at the top of the Edit menu** and support the standard
  shortcuts: **⌘Z** for undo, **⇧⌘Z** for redo.

## Other platforms, briefly

- **iOS, iPadOS:** don't redefine the standard undo gestures (three-finger
  swipe, shaking iPhone). The undo alert title begins with "Undo " or
  "Redo "; add a word or two naming the operation ("Undo Name", "Redo
  Address Change").
- **visionOS:** no extra considerations. **tvOS, watchOS:** not supported.

## Applying it to a desktop data app (suggestions, not the HIG)

- **Undoable:** edits to saved items, lists, labels, deletions from the
  library, layout changes.
- **Name the action:** "Undo Delete Item", "Undo Rename Bookmark".
- **Coalesce continuous adjustments** (dragging a slider) into one undo
  step, and reveal the affected panel or row when undoing.
- **Navigating the view (pan, zoom, moving between records) is usually not
  editing;** consider a separate back/forward history rather than
  flooding the undo stack.
