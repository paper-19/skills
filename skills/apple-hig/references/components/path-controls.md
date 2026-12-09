# Path controls

From HIG → Components → Path controls, read 2026-12-04, paraphrased.

A path control shows the file-system path of a selected file or folder. The
Finder's View → Show Path Bar is the familiar example: a bar at the bottom of
the window shows the selected item's path, or the window folder's path when
nothing is selected.

## Styles

| Style | Appearance | When editable |
|---|---|---|
| Standard | A row of icon-plus-name items from the root disk through parent folders to the selected item. If it's too long, names between the first and last items are hidden. | People can drag an item onto it to select it and show its path. |
| Pop up | Looks like a pop-up button showing the selected item's icon and name; clicking opens a menu of root disk, parent folders and the item. | The menu gains a Choose… command, and dragging an item onto it also works. |

## Best practices

- **Put it in the window body, not the window frame.** Path controls don't
  belong in toolbars or status bars. The Finder's path bar sits at the bottom
  of the window body, not in a status bar.

## macOS

- Path controls are a macOS-only component (`NSPathControl`); none of the
  other platforms support them.

## Applying it to a desktop data app (suggestions, not the HIG)

- **Output and export destinations** can show their folder with a
  pop-up-style path control (with Choose…) in settings or an export sheet,
  rather than a raw path string.
