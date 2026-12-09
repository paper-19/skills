# Text views

From HIG → Components → Text views, read 2026-12-04, paraphrased.

A text view shows multiline, styled text that may be editable. It can be any
height and scrolls when content overflows. By default text is aligned to the
leading edge and uses the system label colour.

## Best practices

- **Use a text view for text that is long, editable or specially
  formatted.** It offers the most options for display and input. For a small
  amount of text use a label, or a text field if it's editable.
- **Keep text legible.** Several fonts, colours and alignments are possible,
  but readability comes first. Support text-size changes (Dynamic Type where
  available) and test with accessibility settings such as bold text on.
- **Make useful text selectable.** If it holds something people might paste
  elsewhere (an error message, a serial number, an IP address), let them
  select and copy it.

## macOS

No extra macOS-specific guidance.

## Other platforms, briefly

- **iOS, iPadOS:** show the keyboard type that suits the content.
- **tvOS:** text views display text; editable text uses text fields instead.
