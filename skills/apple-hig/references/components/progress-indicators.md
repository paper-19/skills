# Progress indicators

From HIG → Components → Progress indicators, read 2026-12-04, paraphrased.

Progress indicators show that the app hasn't stalled while it loads or works
on something long. Some also help people estimate the wait. They are always
transient: shown while an operation runs, gone when it ends.

| Type | For | Appearance |
|---|---|---|
| Determinate | Tasks of known length (file conversion) | Track fills: bars leading → trailing, circular ones clockwise |
| Indeterminate ("activity indicator") | Tasks that can't be measured (loading, syncing complex data) | Animated image: a spinning circle everywhere; **macOS also has an indeterminate bar** |

## Best practices

- **Prefer determinate.** Knowing how long lets people decide whether to do
  something else, retry later or give up.
- **Report progress accurately and evenly.** Reaching 90 % in 5 seconds and
  then taking 5 minutes for the last 10 % makes people doubt the app and can
  feel deceptive. Smooth the pace.
- **Keep it moving.** A still indicator reads as a hang. If the process
  really stalls, say what's wrong and what people can do.
- **Switch a bar from indeterminate to determinate** as soon as the duration
  becomes known.
- **Never switch between spinner and bar.** They differ in shape and size;
  swapping disrupts the layout and confuses.
- **Add a short, accurate description if it helps.** Avoid vague words like
  "loading" or "authenticating", which rarely add anything.
- **Show progress in a consistent place,** so people always know where to
  look.
- **Let people stop the process when feasible.** Offer Cancel if
  interrupting has no bad side effects. If it does (such as losing a partial
  download), offer **Pause** as well as Cancel.
- **Warn when stopping loses work:** show an alert to confirm the
  cancellation or resume.

## macOS

- **Indeterminate indicators can be a bar or a spinner;** both animate to
  show work is happening.
- **Prefer a spinner for background operations or tight spaces.** It's small
  and unobtrusive: good for asynchronous background tasks (fetching from a
  server), inside a text field, or beside a specific control such as a
  button.
- **Don't label a spinner.** People usually just started the operation, so a
  label is redundant.

## Other platforms, briefly

- **iOS, iPadOS:** refresh controls (pull to reload) appear on drag; still
  refresh automatically, and give a title only for useful information such
  as the last update time.
- **watchOS:** indicators are white over the background by default; tint to
  change.
