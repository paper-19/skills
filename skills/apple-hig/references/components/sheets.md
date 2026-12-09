# Sheets

From HIG → Components → Sheets, read 2026-12-04, paraphrased.

A sheet handles a scoped task closely tied to the current context: asking
for specific information or a simple task people finish before returning to
the parent view, such as choosing a file to attach or a place to save.

## Anatomy

- **On macOS a sheet is always modal:** people can't use the parent window
  until they dismiss it. (iOS and iPadOS also allow non-modal sheets.)
- **Common buttons:**

  | Button | Purpose |
  |---|---|
  | Cancel (or Close) | Dismisses without saving changes; found in most sheets |
  | Done | Dismisses after finishing the task or explicitly saving |
  | Back | Goes to the previous step of a multi-step flow, or up a hierarchy; doesn't dismiss |

## Best practices

- **Look beyond sheets for complex or long flows.** On macOS, open a new
  window (good for self-contained work such as editing a document) or offer
  full screen (good for viewing media).
- **One sheet at a time from the main interface.** Closing a sheet should
  return people to the parent, not to another sheet. If an action in a sheet
  needs another sheet, close the first, then optionally reopen it after the
  second is dismissed.
- **Use a non-modal view for supplementary controls** that affect the parent's
  main task while people keep working. On macOS that's a panel.
- **Never offer Done alone.** Pair it with Cancel (leave without saving) or
  Back (previous step); Done by itself implies finishing is the only exit.
- **Don't show Cancel, Done and Back all at once.**

## macOS

A Mac sheet is a card with rounded corners floating over its parent window,
which dims to show it's unavailable until the sheet closes. Other windows in
the app stay usable.

- **Open at a sensible default size** for its content; people don't usually
  expect to resize sheets. Support resizing where expanding the content helps.
- **Don't block the rest of the app.** Opening a sheet brings its parent to
  the front (plus a document window's modeless panels), but people must still
  be able to bring other app windows forward before dismissing it.
- **Use a panel instead when people repeatedly enter input and watch the
  result,** such as find and replace one match at a time.

## Other platforms, briefly

- **iOS, iPadOS:** single-view sheets put Cancel on the leading edge of the
  top toolbar and Done on the trailing edge. Resizable sheets rest at detents:
  large (full height, always supported) and medium (about half). Include a
  grabber, support swipe to dismiss (confirm unsaved changes with an action
  sheet), and prefer page or form styles on iPad.
- **visionOS:** sheets float centred in front of a dimmed parent window, not
  rising from its bottom edge, and shouldn't cover most of it.
- **watchOS:** full-screen, semi-transparent; only for brief, occasional tasks
  needing custom content.

## Applying it to a desktop data app (suggestions, not the HIG)

- **Sheets fit one-off, window-specific tasks:** new-job settings, export
  options, choosing a data source on first launch.
- **Live adjustments while watching the result** (filters, scales,
  calibration) belong in a panel or inspector, not a sheet.
- **Buttons:** Cancel on the leading side, the action ("Start Import",
  "Export") as the default on the trailing side.
