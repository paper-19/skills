# Onboarding

From HIG → Patterns → Onboarding, read 2026-12-04, paraphrased.

Ideally people learn the app simply by using it. If onboarding is needed,
make it **fast, fun and optional.** It happens after launch completes; it's
not part of launching.

## Best practices

- **Teach through interaction.** People learn and remember better by doing
  the task than by reading about it. Let them safely try an action, find a
  feature or test a mechanic.
- **Consider context-specific tips instead of one up-front flow.** Tips
  teach while people make progress and focus on one action at a time.
  Place instructions about a part of the interface next to that part
  (TipKit).
- **If a prerequisite flow is unavoidable, keep it brief and enjoyable,**
  with little to memorise. Teaching too much overwhelms and isn't retained.
- **Make a separate tutorial optional.** If people skip it on first launch,
  don't show it again on later launches, but keep it easy to find, for
  example in a help, account or settings area.
- **Teach your app, not the system or device.**

## Additional content

- **Splash screen, only if needed, and briefly:** a well-designed graphic
  shown just long enough to absorb at a glance without feeling like a delay.
- **Don't make people wait on big downloads.** Ship enough content in the
  package that people can start at once, whether or not they do onboarding
  (see Launching).
- **Keep licence details out of onboarding.** The App Store shows agreements
  and disclaimers before download. If you must include them, integrate them
  without disrupting the flow.

## Additional requests

- **Postpone non-essential setup and customisation.** Sensible defaults let
  most people start without configuring anything.
- **Permission requests:** if the app can't function without access to
  private data or resources, consider asking during onboarding, where you
  can explain why and what people gain. Otherwise ask when people first use
  the feature that needs it (see Requesting permission).
- **Let people use the app before asking for ratings or purchases;**
  engaged people respond more positively.

## Platform considerations

No extra considerations for any platform, macOS included.

## Applying it to a desktop data app (suggestions, not the HIG)

- **No welcome carousel.** Open into a working view with sensible defaults
  (or sample data) so the first thing people see is real content.
- **If no data source is connected,** show an inline empty state in the
  main area explaining how to connect one, rather than a modal wizard.
- **Microphone, location or network permission** is requested only when a
  feature needing it is first used.
- **Teach interactions on the main view with tips** near it, not an
  up-front tutorial.
