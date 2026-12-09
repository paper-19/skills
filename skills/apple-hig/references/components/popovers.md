# Popovers

From HIG → Components → Popovers, read 2026-12-04, paraphrased.

A popover is a transient view that appears above other content when people
click or tap a control or interactive area.

## Best practices

- **Keep it to a small amount of information or a few related tasks.** It
  vanishes after use; a calendar event popover changes date, time or
  calendar and then gets out of the way.
- **Use one to save space** when content is only needed briefly, instead of a
  permanent sidebar or panel.
- **Point the arrow straight at the element that opened it,** and avoid
  covering that element or anything people need while using the popover.
- **Close buttons (Cancel, Done) only when they add clarity,** such as
  leaving with or without saving. Otherwise it closes on a click outside or
  on choosing an item. If multiple selections are allowed, keep it open until
  dismissed explicitly or by clicking outside.
- **Always save work when a non-modal popover closes automatically.** A stray
  click outside can dismiss it; discard work only via an explicit Cancel.
- **One popover at a time.** Never cascade one popover from another; close the
  current one before opening the next.
- **Nothing on top of a popover** except an alert.
- **Let one click close a popover and open another,** especially when several
  bar buttons each open one.
- **Only as big as needed** to show its content and point to its source; the
  system may resize it to fit.
- **Animate size changes** between condensed and expanded states, so it
  doesn't look like a new popover replaced the old one.
- **Don't say "popover" in help;** name the task or control instead ("Select
  the Show button").
- **Never use a popover for a warning;** it's easy to miss or dismiss. Use an
  alert.

## macOS

- **Popovers can be detachable:** dragging one turns it into a separate panel
  that stays on screen while people work elsewhere.
- **Consider allowing detachment** when people may want to keep the content
  visible while looking at other things.
- **Change the look as little as possible when detached,** so the panel still
  feels like the same popover.

## Other platforms, briefly

- **iOS, iPadOS:** no popovers in compact widths; use a sheet or other
  full-screen modal there.
- Not supported in tvOS or watchOS.

## Applying it to a desktop data app (suggestions, not the HIG)

- **Good popover uses:** quick edit of an item's name, a marker's details,
  a filter's value. A detachable popover can become a floating panel for
  values people want to keep in view.
- **Changes in a popover apply live and persist on dismiss;** don't lose
  edits on an outside click.
