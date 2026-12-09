# Managing notifications

From HIG → Patterns → Managing notifications, read 2026-12-04, paraphrased.

Notifications deliver timely, important information whether the device is
locked or in use. **You need permission before sending any.** People can
change that choice in settings and can silence all notifications (bar
government alerts in some regions).

## Integrating with Focus

People want notifications about things they care about, without constant
interruption. The system offers:

- **Focus:** filters notifications during time set aside for sleeping,
  working, reading, driving and so on;
- **Scheduled delivery:** alerts arrive immediately or in a summary at times
  people choose.

People choose which contacts and apps may break through a Focus, and may
allow all Time Sensitive alerts. A Focus may delay the alert, but **the
notification itself is available as soon as it arrives.**

Classify what you send:

- **Communication notifications** (calls, messages) adopt SiriKit intents
  (`INSendMessageIntent`, `UNNotificationContentProviding`); the system uses
  the sender to decide delivery.
- **Non-communication notifications** must each carry a system interruption
  level:
  - **Passive:** read at leisure (a restaurant suggestion).
  - **Active** (default): good to know on arrival (a score update).
  - **Time Sensitive:** directly affects the person and needs attention now
    (account security issue, delivery).
  - **Critical:** urgent health and safety information; extremely rare,
    usually from government agencies or health and home apps. **Requires an
    entitlement.**

| Interruption level | Overrides scheduled delivery | Breaks through Focus | Overrides Ring/Silent switch (iPhone, iPad) |
|---|---|---|---|
| Passive | No | No | No |
| Active | No | No | No |
| Time Sensitive | Yes | Yes | No |
| Critical | Yes | Yes | Yes |

## Best practices

- **Be honest about urgency.** People can turn everything off; a high
  level for low-priority content erodes trust.
- **Time Sensitive only for things happening now or within an hour.** The
  first such alert from your app triggers a system explanation with a way to
  turn it off, and the system keeps asking people to re-evaluate it
  (`UNNotificationInterruptionLevel`).

## Sending marketing notifications

- **No marketing or promotional notifications without explicit opt-in.**
- **Never send marketing as Time Sensitive;** it must never break through a
  Focus or scheduled delivery.
- **Ask permission with a clear explanation** (alert, modal view or other
  interface) of what you'll send and an obvious way to opt in or out.
- **Provide in-app settings** where people can change notification choices
  later (see Settings).

## Platform considerations

No extra considerations for macOS (or iOS, iPadOS, tvOS, visionOS).

## Other platforms, briefly

- **watchOS:** iPhone notification settings apply to the same apps on the
  Watch by default. People manage them in the Watch app on iPhone, or swipe
  left on an arriving notification for options such as Mute 1 Hour or Turn
  off Time Sensitive.

## Applying it to a desktop data app (suggestions, not the HIG)

- **Notify only when the app isn't in front and something happened** the
  person asked to hear about: a scheduled job started or finished, a
  watched value crossed a threshold, a device or connection was lost.
- **Use Passive or Active;** Time Sensitive only for a genuinely immediate
  event such as a job failing because the disk is full.
- **Ask for permission when the person first enables such an alert,** not at
  launch, and keep per-event toggles in Settings.
