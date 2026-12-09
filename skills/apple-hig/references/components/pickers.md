# Pickers

From HIG → Components → Pickers, read 2026-12-04, paraphrased.

A picker shows one or more scrollable lists of distinct values to choose
from. There are several system styles with different values and looks; the
values and their order depend on the device language. Pickers enter single
or multipart values. Date pickers add other entry routes, such as picking a
day on a calendar or typing digits.

## Best practices

- **Use a picker for medium-to-long lists.**

  | List length | Use |
  |---|---|
  | Short | Pull-down button (a picker is too heavy) |
  | Medium to long | Picker |
  | Very large | List or table (resizable height; tables can have an index for fast jumps) |
- **Order values predictably and logically.** Many values are hidden until
  people interact, so they should be guessable (an alphabetical country list).
- **Show the picker in context, not in a new view.** It works best below or
  near the field being edited, typically at the bottom of a window or in a
  popover.
- **Consider coarser minute steps in date pickers.** The default minute list
  has 60 values (0–59). Any interval that divides 60 evenly works, such as
  quarter hours (0, 15, 30, 45).

## macOS

- **Choose the date picker style that fits:**

  | Style | Suits |
  |---|---|
  | Textual | Limited space; people entering a specific date and time |
  | Graphical | Browsing days on a calendar, choosing a date range, or when a clock face fits the app |

  AppKit: `NSDatePicker`.

## Other platforms, briefly

- **iOS, iPadOS:** date picker styles are compact (button opening a modal
  editor; use when space is tight), inline, wheels and automatic. Modes are
  date, time, date and time, and countdown timer (up to 23 h 59 min; not in
  inline or compact styles).
- **tvOS:** available through SwiftUI.
- **watchOS:** wheels style driven by the Digital Crown; long lists appear as
  a button that opens the options.
