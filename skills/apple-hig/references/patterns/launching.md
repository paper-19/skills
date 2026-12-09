# Launching

From HIG → Patterns → Launching, read 2026-12-04, paraphrased.

Launching starts when someone opens the app (including any first download)
and ends when the first screen is ready. Onboarding, if any, comes after.

## Best practices

- **Launch instantly.** People want to start right away and may not wait
  more than a couple of seconds.
- **Provide a launch screen only where the platform requires one** (iOS,
  iPadOS, tvOS). **macOS doesn't use launch screens** (nor do visionOS or
  watchOS).
- **If you need a splash screen, put it at the start of onboarding.** A
  splash screen is a graphic that briefly conveys branding or other
  necessary information. Without onboarding, show it once launch has
  finished, never in place of the launch.
- **Restore previous state on relaunch.** Don't make people retrace their
  steps. Restore fine detail: scroll positions, and windows in the same
  state and place they were left.

## Launch screens (not macOS)

For reference only; a Mac app doesn't have one.

- **Downplay it.** It isn't onboarding, a splash screen or a canvas for
  art; its only job is to make the app feel quick and ready.
- **Make it nearly identical to the first screen,** so nothing flashes when
  it's replaced. If the app first shows a solid colour, the launch screen is
  just that colour. Match the current orientation and appearance.
- **No text,** since launch-screen content is static and isn't localised.
- **No advertising or logos,** unless they're a fixed part of the first
  screen; don't make it look like a splash screen or About window.

## Platform considerations

No extra considerations for macOS.

## Other platforms, briefly

- **iOS, iPadOS:** launch in the device's current orientation if both are
  supported; otherwise in the supported one. Landscape-only apps must work
  whichever way the device is turned.
- **tvOS:** the launch screen is static. Live-viewing apps may start
  playback after a few seconds of inactivity.
- **visionOS:** consider opening in the Shared Space even if the app is
  fully immersive, with a control to enter the Full Space when people
  choose.

## Applying it to a desktop data app (suggestions, not the HIG)

- **Show the main window immediately** with the saved layout; connect to
  devices or data sources asynchronously and show their status in place.
- **Restore everything:** window frames, dock sizes, last view, zoom and
  selected library items.
- **Don't auto-start anything consequential on launch** (writing,
  sending, long jobs). Resuming a passive activity is reasonable if it was
  running at quit, but make it obvious.
- **No splash screen;** an About window covers branding.
