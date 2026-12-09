# Settings

From HIG → Patterns → Settings, read 2026-12-04, paraphrased.

People expect apps to just work, but like being able to tailor them. The
system Settings app (System Settings on the Mac) handles global things:
appearance, network, accounts, accessibility, language and region. On some
platforms it also holds per-app permissions (location, microphone, camera)
and integrations (notifications, Siri, Search).

An app can add its own settings area for **general settings** that shape the
whole experience (interface style, saving behaviour). Settings that affect
only one task belong **inside that task**, so people needn't leave it.

## Best practices

- **Choose defaults that suit the most people.** Good defaults mean people
  can start without adjusting anything; detect the best performance level
  for the hardware rather than asking.
- **Keep the number of settings small.** Too many make the app feel less
  approachable and any one setting harder to find.
- **Open settings the way people expect:** ⌘, (Command–Comma) in apps, Esc in
  games.
- **Don't ask for what you can detect.** Detect connected accessories or
  controllers, and whether Dark Mode is on, instead of asking.
- **Respect systemwide settings; don't duplicate them.** Accessibility,
  scrolling behaviour and authentication belong to the system. A private
  copy suggests the system setting doesn't apply to your app, or that
  changing yours affects other apps.

## General settings

- **Put general, rarely changed options in the settings area.** Opening it
  interrupts work, so it should hold things people don't change often:
  window configuration, keyboard mappings, saving behaviour, account
  options.

## Task-specific options

- **Put task-specific options where the task happens.** Showing or hiding
  parts of the view, reordering a collection, filtering a list: offer these
  on the screen they affect. In a separate settings area they lose context,
  force people to suspend the task, and hide the result until they return.
  (In games, players change approach through gameplay, not settings.)

## System settings

- **Add only the most rarely changed options to the system Settings app.** If
  you do, consider a button in your UI that opens it directly.

## macOS

Choosing **Settings…** in the App menu opens the app's custom settings
window. It usually has a toolbar of buttons that switch between **panes**,
each a group of related settings.

- **Put a Settings item in the App menu.** Don't put a settings button in a
  window's toolbar; it takes space from frequently used commands.
  Document-level options go under an item in the **File menu**.
- **Dim the settings window's minimise and zoom (maximise) buttons.** ⌘,
  reopens it instantly, so it needn't live in the Dock, and the window
  sizes itself to the current pane, so there's nothing to expand.
- **Use a non-customisable toolbar that stays visible and always shows the
  active pane's button.** It names the areas people can change and is how
  they navigate; a stable layout helps them find things.
- **Title the window after the visible pane.** With no panes, title it
  "*App Name* Settings".
- **Reopen the last viewed pane.** People often revisit related settings.

## Other platforms, briefly

- **watchOS:** apps don't add settings to the system Settings app. Put a few
  essential options at the bottom of the main view, or use a More menu.

## Applying it to a desktop data app (suggestions, not the HIG)

- **Settings window (⌘,):** data-source or device defaults, output
  locations and formats, keyboard shortcuts. Panes in a fixed toolbar,
  title follows the pane, reopens on the last pane.
- **In context, not in Settings:** view parameters such as zoom, chart
  scale, colour map, refresh rate, column visibility and list filters stay
  on the panels they change.
- **Follow system appearance, accent colour and Reduce Motion** rather than
  adding app-level copies.
