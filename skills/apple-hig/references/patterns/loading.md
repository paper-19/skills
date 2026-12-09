# Loading

From HIG → Patterns → Loading, read 2026-12-04, paraphrased.

The ideal load is finished before anyone notices it. Whatever the app loads
(assets, levels, other content), design it so it doesn't disrupt the
experience.

## Best practices

- **Show something as soon as possible.** An empty view reads as a fault.
  Show placeholder text, graphics or animation, and swap in real content as
  it arrives.
- **Let people keep working while content loads.** Load in the background
  so other actions stay available (a game might load the next level while
  players read about it or browse a menu).
- **If a long wait is unavoidable, make it worthwhile:** tips, hints or an
  introduction to new features. Estimate the remaining time accurately, so
  the filler neither runs out too soon nor has to repeat.
- **Download large assets in the background** to speed up install and
  launch. The Background Assets framework can schedule downloads right
  after install, during updates, or at other quiet times.

## Showing progress

- **Say clearly that content is loading and how long it may take.** If
  loading lasts more than a moment or two, use a system progress indicator:
  - **determinate** when you know the duration or amount;
  - **indeterminate** when you don't.
  (See Components → Progress indicators.)
- **Games may use a custom loading view** with animation and elements in the
  game's own style, since standard indicators can feel out of place there.

## Platform considerations

No extra considerations for macOS (or iOS, iPadOS, tvOS, visionOS).

## Other platforms, briefly

- **watchOS:** avoid loading indicators where possible; people expect
  instant interactions. If content needs a second or two, an indicator is
  still better than a blank screen.

## Applying it to a desktop data app (suggestions, not the HIG)

- **Open the window straight away** with the last layout and an empty
  chart or canvas frame, then fill it as data arrives.
- **Connections, scans and file imports run in the background;** the main
  view, settings and the library stay usable meanwhile.
- **Use a determinate bar** for imports and jobs with a known size, an
  indeterminate spinner only for waits with no measurable end (such as
  waiting for a device or server to respond).
