# Feedback

From HIG → Patterns → Feedback, read 2026-12-04, paraphrased.

Feedback tells people what's happening, what they can do next, what their
actions did, and how to avoid mistakes. It can convey:

- the current status of something;
- success or failure of an important task;
- a warning about an action with negative consequences;
- a chance to correct a mistake or problem.

**Match the delivery to the significance.** Status works best passively,
available when people look for it. A risk of data loss must interrupt, so
people can avoid it.

## Best practices

- **Make all feedback accessible.** Combine channels (colour, text, sound,
  haptics) so it reaches people who have muted the device, looked away or
  use VoiceOver.
- **Put status feedback in the interface,** next to the items it describes,
  so people see it without acting or leaving their context. Mail shows the
  last update time and unread count in the mailbox toolbar: unobtrusive but
  easy to check.
- **Reserve alerts for critical, ideally actionable, information.** Alerts
  break the current context, so the interruption must match the importance.
  Used too often or for trivia, they lose their force.
- **Warn before unexpected, irreversible data loss.** Don't warn when loss
  is the expected result: the Finder doesn't confirm every move to the
  Trash.
- **Confirm completion only for significant tasks.** People expect actions
  to succeed, so they mostly need to hear about failure. Save explicit
  success confirmation for important events (a payment, for example).
- **When a command can't run, say so and say why.** Maps explains it can't
  route from a place to the same place rather than silently doing nothing.

## Platform considerations

No extra considerations for macOS (or iOS, iPadOS, tvOS, visionOS).

## Other platforms, briefly

- **watchOS:** avoid indeterminate (loading) indicators; an animation makes
  people think they must keep watching. Promise a notification when the
  process finishes instead.

## Applying it to a desktop data app (suggestions, not the HIG)

- **Passive status in place:** connection state, throughput, dropped data,
  elapsed time, all shown in a status bar or beside the relevant control.
- **Interrupt only for real trouble:** a device or connection lost
  mid-task, disk full, a delete that can't be undone.
- **Disabled commands should explain themselves** (for example "Connect a
  data source to start") rather than doing nothing.
