# Steppers

From HIG → Components → Steppers, read 2026-12-04, paraphrased.

A stepper is a two-segment control for increasing or decreasing an
incremental value. It shows no value itself, so it sits next to a field that
does.

## Best practices

- **Make the affected value obvious.** Because the stepper has no value
  display, people must be able to tell which value they're changing.
- **Pair with a text field when big changes are likely.** A stepper alone
  suits small adjustments of a few clicks. When values vary widely, people
  want to type the exact number (a print dialog's copy count has both).

## macOS

- **For large ranges, support Shift-click for bigger steps,** for example
  10 times the normal increment.

## Other platforms, briefly

No extra guidance for iOS, iPadOS or visionOS. Not supported in watchOS or
tvOS.
