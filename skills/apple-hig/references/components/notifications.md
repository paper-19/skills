# Notifications

From HIG → Components → Notifications, read 2026-12-04, paraphrased.

A notification delivers timely, valuable information people can take in at a
glance. People must consent before you send any. They then use settings to
pick notification styles and delivery times for different urgency levels.

## Anatomy

Depending on platform, a notification can appear as:

- a banner or view on the Lock Screen, Home Screen, Home View or **desktop**;
- a **badge** on the app icon;
- an item in **Notification Center**.

Communication notifications (calls, messages) get a distinct look with
prominent contact images and group names instead of the app icon.

## Best practices

- **Be concise and informative.** People enable notifications for quick
  updates.
- **Don't send repeats for the same thing,** even if people haven't
  responded. They read notifications when convenient; repeats clutter
  Notification Center and push people to turn all of yours off.
- **Don't tell people to do tasks in the app.** Instructions are forgotten
  once dismissed. If a simple task can be done without opening the app,
  provide a notification action.
- **Use an alert, not a notification, for errors.**
- **Handle the foreground case gracefully.** While the app is frontmost its
  notifications don't appear, but the data still arrives. Show it
  discoverably but quietly: bump a badge or slip the new data into the
  current view (Mail just adds the message to the visible list).
- **Leave out sensitive, personal or confidential information;** others may
  see the screen.

## Content

- The **title** appears at the top. Communication notifications show the
  sender's name there; others show the app name if you give no title.
- **Write a short title when it adds context:** a headline, event name or
  email subject. If the best you have is generic ("New Document"), let the
  system show the app name instead. Title-style capitalisation, no ending
  punctuation.
- **Body text:** succinct, complete sentences in sentence case with proper
  punctuation. Don't truncate yourself; the system does it when needed.
- **Provide generic text for hidden previews.** If people hide previews, the
  system shows only the app icon and the title "Notification". Supply body
  text that says what it is without detail ("Friend request", "New comment",
  "Reminder", "Shipment"), in sentence case.
- **Don't include your app name or icon;** the system adds a large app icon
  at the leading edge (or the sender's image badged with a small app icon).
- **Consider a sound** to set your notifications apart. Custom sounds must be
  short, distinctive and professionally produced; system alert sounds are
  fine too. Never rely on sound to carry important information. Vibration
  can't be triggered programmatically.

## Notification actions

A notification can show a detail view with **up to four buttons** for actions
that don't need the app (Calendar's Snooze).

- **Offer useful, time-saving actions that fit the context.** Button labels:
  short, title case, describing the result; no app name or extras; brief
  enough to avoid truncation; mindful of localisation.
- **No action that just opens the app;** clicking the notification already
  does that.
- **Prefer non-destructive actions.** If one is destructive, give enough
  context; the system styles it distinctly.
- **Give each action a simple interface icon,** shown on the trailing side of
  the title; an SF Symbol or an edited one works.

## Badging

A badge is a small filled oval with a number on the app icon, counting unread
notifications. It disappears once they're dealt with and returns when new
ones arrive. People can switch badges off.

- **Use a badge only for the count of unread notifications,** never for other
  numbers (weather, dates, prices, scores).
- **Don't rely on badges for essential information;** they can be off. Make
  important information easy to find as soon as the app opens.
- **Keep the badge current;** update it as soon as people open the
  notifications. Setting the count to zero clears that app's notifications
  from Notification Center.
- **Don't fake a badge** with a custom image or component; people who turned
  badges off will be annoyed.

## macOS

No extra macOS-specific guidance; the rules above apply to desktop banners,
Notification Center and Dock badges.

## Other platforms, briefly

- **watchOS:** short look (brief, discreet, never the only route for critical
  information) then long look (scrollable, sash at top, Dismiss at bottom, up
  to four custom actions; static interface required, dynamic preferred;
  system-matching background is white at 18 % opacity). Double tap triggers
  the first non-destructive action, so list the most common one first.
