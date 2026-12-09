# Entering data

From HIG → Patterns → Entering data, read 2026-12-04, paraphrased.

When you need information, make it easy to give and hard to get wrong. Data
entry is tedious however people do it, so:

- **gather as much as possible in advance** to reduce what people must
  supply;
- **support every available input method** so people can use the one that
  suits them.

## Best practices

- **Get information from the system when you can.** Don't ask for what you
  can read from settings or obtain with permission (location, calendar).
- **Be clear about what you need.** Use a prompt inside the field (such as
  "username@company.com") or a label ("Email"). Prefill sensible defaults to
  cut decisions and speed entry.
- **Use a secure text field for sensitive data;** it hides each character,
  usually as a small filled circle (`SecureField`).
- **Never prefill a password field.** Ask for it each time, or use biometric
  or keychain authentication (see Managing accounts).
- **Offer choices instead of typing where possible.** Picking from a list is
  usually faster even with a keyboard; use a picker, menu or other
  selection control.
- **Accept drag and drop and paste.** They ease entry and make the app feel
  part of the system.
- **Validate as people type.** Correcting a long form after the fact is
  frustrating; flag a problem as soon as it's detected. For numbers, use a
  **number formatter**, which accepts only numeric input and can display a
  fixed number of decimal places, a percentage or currency.
- **Make required data obvious.** If a Next or Continue button follows the
  fields, enable it only once the required data is present.

## macOS

- **Use an expansion tooltip for clipped text.** It behaves like a normal
  tooltip, appearing when the pointer rests on the field, and shows the
  full value when the field is too narrow to display it (see Offering help).

## Other platforms, briefly

- **tvOS:** a digit entry view can obscure the numbers entered
  (`isSecureDigitEntry`).
- **visionOS:** the system text field shows entered data only to the
  wearer; a secure field blurs automatically when streamed over AirPlay.

## Applying it to a desktop data app (suggestions, not the HIG)

- **Numeric entry with units:** accept typed values with units ("2.5 GB",
  "150ms"), paste and drag; format consistently and reject non-numeric
  input as it is typed, with an inline explanation.
- **Prefer pickers** for modes, units, resolutions and data sources;
  detect what's available rather than asking.
- **Truncated values** in narrow fields (long names, paths) get an
  expansion tooltip.
