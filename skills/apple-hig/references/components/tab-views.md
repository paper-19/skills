# Tab views

From HIG → Components → Tab views, read 2026-12-04, paraphrased.

A tab view presents several mutually exclusive panes in the same area, with a
tabbed control to switch between them. It's a Mac component (`NSTabView`).

## Best practices

- **Use it for closely related content.** A tab view strongly signals
  enclosure, and people expect the tabs' contents to be related.
- **Controls in a pane affect only that pane.** Panes are mutually exclusive,
  so each must be self-contained.
- **Label every tab with what its pane contains,** so people can predict it
  before clicking. Usually nouns or short noun phrases; a short verb phrase
  can suit some cases. Title-style capitalisation.
- **Don't use a pop-up button to switch panes.** Tabs take one click and show
  every choice; a pop-up takes two and hides them. A pop-up is a fair
  alternative only when there are too many panes for tabs.
- **No more than six tabs.** More is overwhelming and causes layout problems;
  beyond that, consider another design, such as listing each pane as an
  option in a pop-up button menu.

## Anatomy

- **The tabbed control sits on the top edge** of the content area.
- **It can be hidden** when the app switches panes programmatically. With
  the control hidden, the content area can be borderless, bezeled or
  bordered with a line; a borderless area can be solid or transparent.
- **Inset the tab view** with a margin of window body on every side. That
  looks tidy and leaves room for controls unrelated to the tabs. Running it to
  the window edges is possible but unusual.

## Other platforms, briefly

- Not supported in iOS, iPadOS, tvOS or visionOS; on iOS and iPadOS use a
  segmented control for similar behaviour.
- **watchOS:** tab views appear as page controls.
