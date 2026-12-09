# Keyboards

From HIG → Inputs → Keyboards, read 2026-12-04, paraphrased. The shortcut
tables are Apple's.

Mac users have a physical keyboard all the time. A keyboard shortcut is a
primary key plus one or more modifiers (Control, Option, Shift, Command)
mapped to a command. Apple's standard shortcuts work the same across the
system and most apps, so what people learn carries over.

## Best practices

- **Support Full Keyboard Access.** People can turn it on (System Settings →
  Accessibility) to reach windows, menus, controls and system features from
  the keyboard alone. Test the app with it on.
- **Respect the standard shortcuts.** For a frequent app-specific action,
  make a new shortcut rather than repurposing a standard one people already
  associate with something else.

## Standard shortcuts

- **Don't repurpose them,** unless the standard action makes no sense in the
  app. An app with no text styling has no use for Italic, so ⌘I could
  become Get Info, for example.

### Moving focus (Full Keyboard Access)

| Shortcut | Action |
|---|---|
| ⇧Tab | Move through controls in reverse |
| ⌃Tab / ⌃⇧Tab | Next / previous group of controls (or the next table, when Tab moves between cells) |
| ⌃← → ↑ ↓ | Move to another value or cell within a view, such as a table |
| ⌃F1 | Turn Full Keyboard Access on or off |
| ⌃F2 / ⌃F3 / ⌃F4 / ⌃F5 / ⌃F6 | Focus the menu bar / the Dock / the active window / the toolbar / the next panel |
| ⌃⇧F4 / ⌃⇧F6 | Previous window / previous panel |
| ⌘F5 | VoiceOver on or off |

### App and window commands

| Shortcut | Action |
|---|---|
| ⌘, | Open the app's settings window |
| ⌘? | Open the app's Help menu |
| ⌘. | Cancel an operation |
| Esc | Cancel the current action or process |
| ⌘H / ⌥⌘H | Hide the app / hide all other apps |
| ⌘M / ⌥⌘M | Minimise the window / all the app's windows |
| ⌘W / ⇧⌘W / ⌥⌘W | Close the window / a file and its windows / all the app's windows |
| ⌘Q | Quit |
| ⌘` / ⇧⌘` | Next / previous window of the frontmost app |
| ⌃⌘F | Enter full screen |
| ⌥⌘T | Show or hide a toolbar |
| ⌥⌘I | Show an inspector window |
| ⌘I | Show an Info window (or Italic, in text) |
| ⌘N / ⌘O | New document / open a document |
| ⌘S / ⇧⌘S | Save / duplicate or Save As |
| ⌘P / ⇧⌘P | Print / Page Setup |

### Editing and finding

| Shortcut | Action |
|---|---|
| ⌘Z / ⇧⌘Z | Undo / Redo |
| ⌘X / ⌘C / ⌘V | Cut / Copy / Paste |
| ⇧⌘V / ⌥⇧⌘V | Paste as (e.g. as Quotation) / Paste and Match Style |
| ⌥⌘C / ⌥⌘V | Copy style / apply style |
| ⌃⌘C / ⌃⌘V | Copy / apply formatting settings |
| ⌘A / ⇧⌘A | Select all / deselect all |
| ⌘F | Open a Find window (or focus find) |
| ⌥⌘F | Jump to the search field |
| ⌘G / ⇧⌘G | Find next / previous |
| ⌘E | Use the selection for Find |
| ⌘J | Scroll to the selection |
| ⌘B / ⌘I / ⌘U | Bold / Italic / Underline |
| ⌘T / ⇧⌘C | Fonts window / Colors window |
| ⌘[ / ⌘] / ⌘\| | Align left / right / centre |
| ⌘: / ⌘; | Spelling window / find misspelled words |
| ⌘- / ⇧⌘= | Decrease / increase the size of the selection |
| ⌃⌘D | Look up the selected word in Dictionary |
| ⌃⌘Space | Special Characters (Emoji & Symbols) |

Shift with arrows extends a selection; adding Option extends by word or
paragraph, and Command by line or document.

### Reserved by the system

⌘Space and ⌥⌘Space (Spotlight), ⌘Tab and ⇧⌘Tab (switch apps), ⌥⌘Esc
(Force Quit), ⇧⌘3 / ⇧⌘4 and their ⌃ versions (screenshots), ⌥⌘D (Dock),
⌥⌘8 and ⌥⌘- / ⌥⌘= (screen zoom), ⌃⌥⌘8 (invert colours), ⌃⌥⌘, and ⌃⌥⌘.
(contrast), ⇧⌘Q (log out), ⌃Space and ⌃⌥Space (input sources), F11 (show
desktop).

## Custom shortcuts

- **Only for the most frequent app-specific commands.** Too many make the app
  seem hard to learn.
- **Modifiers, as people expect:**

  | Modifier | Use |
  |---|---|
  | Command ⌘ | The main modifier: prefer it |
  | Shift ⇧ | A secondary modifier, for a command related to the unshifted one |
  | Option ⌥ | Sparingly: less common commands and power features |
  | Control ⌃ | Avoid: the system uses it for focus, screenshots and more |

- **Modifier conventions in dragging:** ⌘ while dragging moves items as a
  group. ⇧ while resizing keeps the aspect ratio. Holding an arrow key moves
  the selection by the smallest unit until released.
- **Keyboard layouts:** ⌘ alone is usually safe. Other modifiers can collide
  with characters some layouts need (French ⌥5 types "{"), so prefer extra
  modifiers only with letters.
- **List modifiers in this order:** Control, Option, Shift, Command (⌃⌥⇧⌘).
- **Don't add Shift for a key's upper character:** Help is ⌘?, not ⇧⌘/.
- **Let the system localise and mirror shortcuts** for other keyboards and
  right-to-left layouts.
- **Don't extend an unrelated shortcut with a modifier:** ⇧⌘Z means Redo to
  everyone, so it can't be something unrelated to undo.

## Applying it to an app

- **Repurposing a standard shortcut** is acceptable only when the app has
  no use for its standard meaning (for example ⌘B or ⌘I in an app with no
  text styling) and the new meaning is closely related or conventional
  elsewhere (⌥⌘I for an inspector). Write down every shortcut you
  repurpose and why.
- **App-specific shortcuts** (for example ⌘K for a command palette) should
  be checked against the standard and reserved tables above so they don't
  clash.
- **⌘1–⌘9** to switch tabs, views or workspaces is the common pattern.
