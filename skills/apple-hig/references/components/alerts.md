# Alerts

From HIG → Components → Alerts, read 2026-12-04, paraphrased.

An alert delivers critical information people need straight away: a problem,
a warning that an action may destroy data, or a chance to confirm an
important action they started. It is modal and looks different on each
platform.

## Best practices

- **Use alerts sparingly.** Each one interrupts. Keep them to essential
  information and useful actions so people keep paying attention.
- **Don't alert just to inform.** Non-actionable news belongs in context; Mail
  shows a connection indicator people can click for details rather than an
  alert.
- **Don't alert for common, undoable actions,** even destructive ones.
  Deleting a file is intentional and undoable. Do alert for rare destructive
  actions that can't be undone.
- **No alerts at launch.** Make new information discoverable instead. For a
  startup problem (no network, say), show cached or placeholder data and a
  quiet label describing the problem.

## Content

Every alert has a title, optional informative text and **up to three
buttons**. On macOS an alert can also have a text field, an icon, an
accessory view, a suppression checkbox and a Help button.

- **Be direct, neutral and approachable.** Don't be vague or accusatory, and
  don't play down severity.
- **The title states the situation clearly and briefly:** what happened, in
  what context and why. Not "Error" or "Error 329347 occurred", and not so
  long it wraps past **two lines**. A full sentence takes sentence case and
  ending punctuation; a fragment takes title case and none.
- **Informative text only if it adds value,** as short as possible, in
  complete sentences.
- **Don't explain the buttons;** clear text and titles suffice. If you must,
  say "choose" and use the exact button title without quotes.
- **A text field only when input is needed to resolve the situation,** such
  as a secure field for a password.

## Buttons

- **One- or two-word titles describing the result,** preferably verbs tied
  to the text ("View All", "Reply", "Ignore"). Title case, no punctuation.
- **"OK" only for purely informational alerts,** and never "Yes"/"No". In a
  confirmation, OK is ambiguous; say "Erase", "Convert", "Clear", "Delete".
- **Always call the cancelling button "Cancel".**
- **Placement:** the likeliest button, and always the default button, goes on
  the trailing side of a row (top of a stack). Cancel goes on the leading
  side (bottom of a stack).
- **Use the destructive style only when the destruction wasn't what people
  deliberately chose.** After choosing Empty Trash, the confirming Empty Trash
  button stays normal so Return works; an unintended destructive outcome
  deserves the red style.
- **Any destructive action needs a Cancel button,** and Cancel is never the
  default. To make people read rather than press Return, make no button the
  default. A lone default button should be titled Done, not Cancel.
- **Offer quick ways to cancel:**

  | Action | Platform |
  |---|---|
  | Escape or Command-Period (⌘.) | macOS, iOS and iPadOS with a keyboard, visionOS |
  | Exit to the Home Screen | iOS, iPadOS |
  | Menu button on the remote | tvOS |

## macOS

- **The app icon appears automatically;** you can substitute another icon or
  symbol.
- **Repeating alerts can offer a suppression checkbox** so people can stop
  further occurrences.
- **An accessory view** can add necessary extra information (`accessoryView`).
- **A Help button** can open the relevant help (see Buttons → Help buttons).
- **Use the caution symbol (`exclamationmark.triangle`) sparingly,** only
  when extra attention is truly needed, such as possible unexpected data
  loss. Not for actions whose purpose is to overwrite or remove data, like
  save or Empty Trash.

## Other platforms, briefly

- **iOS, iPadOS:** use an action sheet, not an alert, for choices about an
  intentional action; avoid alerts long enough to scroll.
- **visionOS:** alerts anchor in front of the window; accessory views are at
  most 154 pt tall with a 16 pt corner radius.

## Applying it to a desktop data app (suggestions, not the HIG)

- **Device unplugged, connection lost or a stalled stream:** show an
  in-window status indicator, not an alert. Reserve alerts for things like
  overwriting an existing file.
- **Button titles name the action:** "Replace", "Discard Changes",
  "Cancel", never "OK" for a confirmation.
