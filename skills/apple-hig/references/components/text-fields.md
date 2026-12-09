# Text fields

From HIG → Components → Text fields, read 2026-12-04, paraphrased.

A text field is a rectangular area for entering or editing a small, specific
piece of text.

## Best practices

- **Use it for small amounts of information,** such as a name or email
  address. Longer input belongs in a text view.
- **Hint at the purpose with placeholder text** ("Email", "Password") shown
  while the field is empty. Placeholder text vanishes once people type, so a
  separate label describing the field is often worth adding.
- **Use a secure text field for sensitive data** such as passwords, always.
- **Size the field to the expected text.** Its width tells people roughly how
  much to enter.
- **Space multiple fields evenly** so each field clearly belongs to its
  label. Stack them vertically where possible and use consistent widths (for
  example one width for first and last name, another for address and city).
- **Tab order must follow a logical sequence.** The system usually gets this
  right without customisation.
- **Validate when it makes sense, at the right moment.** If only digits are
  valid, tell people when they type anything else. An email address is best
  checked when focus leaves the field; a new user name or password must be
  checked before people move on.
- **Use a number formatter for numeric data.** It restricts input to numbers
  and can show a fixed number of decimal places, a percentage or currency.
  Don't assume a presentation: number formats vary a lot by locale.
- **Choose line-break behaviour to suit the field.** By default overflowing
  text is clipped. Alternatives: wrap at character or word boundaries, or
  truncate with an ellipsis at the beginning, middle or end.
- **Consider an expansion tooltip** that shows the full text of a clipped or
  truncated field when the pointer hovers over it.
- **Minimise text entry on tvOS and watchOS** (buttons or lists instead), and
  show the right virtual keyboard on touch platforms.

## macOS

- **To pair free text with a list of choices, use a combo box.**

## Other platforms, briefly

- **iOS, iPadOS:** offer a Clear button at the trailing end; leading-end
  images show purpose, trailing-end buttons add features (such as
  Bookmarks).
- **watchOS:** show a text field only when necessary; prefer a list of
  options.
