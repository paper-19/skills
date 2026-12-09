# Labels

From HIG → Components → Labels, read 2026-12-04, paraphrased.

A label is static, non-editable text that people can read and often copy.
Labels appear throughout the interface and tell people where they are and
what they can do. The term covers:

- text inside a button saying what it does (Edit, Cancel, Send);
- text describing each item in a list, often with a symbol or image;
- text in a view that introduces a control or describes an available task.

Component-specific pages (buttons, menus, lists and tables) add their own
rules for text.

## Best practices

- **Use a label for small amounts of text that needn't be edited.** Small
  editable text: a text field. Large text, editable or not: a text view.
- **Prefer system fonts.** Labels support plain or styled text and text-size
  changes by default. If you restyle or use a custom font, keep it legible.
- **Use the system label colours to express importance.** There are four
  levels:

  | System colour | Use for | macOS API | iOS, iPadOS, tvOS, visionOS API |
  |---|---|---|---|
  | Label | Primary information | `labelColor` | `label` |
  | Secondary label | Subheadings, supplementary text | `secondaryLabelColor` | `secondaryLabel` |
  | Tertiary label | Text describing an unavailable item or behaviour | `tertiaryLabelColor` | `tertiaryLabel` |
  | Quaternary label | Watermark text | `quaternaryLabelColor` | `quaternaryLabel` |

- **Make useful label text selectable.** Error messages, locations, IP
  addresses and the like should be selectable and copyable.

## macOS

- AppKit draws non-editable text with `NSTextField` with `isEditable` off.
  In a custom UI, the equivalent is a text element that can still be selected
  and copied where the content is useful.

## Other platforms, briefly

- **watchOS:** system date, time and countdown/count-up timer text components
  format themselves, fit the space and update without app work; good for
  complications.
