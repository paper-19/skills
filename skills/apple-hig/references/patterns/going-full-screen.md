# Going full screen

From HIG → Patterns → Going full screen, read 2026-12-04, paraphrased.

Mac, iPad and iPhone have full-screen modes that expand a window to fill the
display, hide system controls and remove distractions. Apple TV and Apple
Watch apps already fill the screen. Vision Pro has no full-screen mode;
people enlarge windows or use the Digital Crown for immersion.

## Best practices

- **Support full screen where it helps:** games, media (video, slideshows)
  and in-depth tasks that benefit from focus.
- **Adapt the layout, but never resize the window in code.** Keep essential
  content prominent and use the extra space well, for example by adjusting
  proportions without changing which items appear. Keep changes subtle so
  the interface stays consistent and the transition isn't jarring.
- **Keep essential features reachable.** People should finish their task
  without leaving full screen; a media view keeps playback controls visible
  or easy to reveal.
- **Except in games, let people reveal the Dock** on macOS (and iPadOS) so
  they can reach other apps. A full-screen game may hide the Dock entirely
  (`hideDock` in AppKit) to avoid accidental reveals.
- **Resume where people left off.** When they switch away, pause things like
  games or slideshows so nothing is missed on return.
- **Let people decide when to leave full screen.** It shouldn't end by
  itself on switching apps or finishing an activity such as a film.
- **Hide toolbars and navigation temporarily to put content first** (photos,
  reading). Restore them with a familiar action, such as moving the pointer
  to the top of the screen. Keep controls visible when they're needed for
  navigation or the task.

## macOS

- **Use the system full-screen implementation** (`toggleFullScreen(_:)`). It
  handles every context, including the camera housing at the top centre of
  some Mac displays.
- **In games, don't change the display mode** on entering full screen.
  People own that choice, and switching doesn't improve performance.
- **People choose when to enter full screen.** Offer the window's Enter Full
  Screen button, a View menu item, and **⌃⌘F** (Control–Command–F). Avoid a
  custom menu of window modes; a game may add its own toggle.

## Other platforms, briefly

- **iOS, iPadOS:** the Home indicator hides soon after launch and returns
  when people touch the bottom of the screen, allowing a single swipe to
  exit. Keep that. If it causes accidental exits, require two swipes by
  deferring system gestures.
- **tvOS, visionOS, watchOS:** not supported.

## Applying it to a desktop data app (suggestions, not the HIG)

- **Full screen suits a "monitor" view** of the main chart or canvas. Let
  it take the extra space; keep the same panels, only rebalanced.
- **The primary controls stay reachable;** docks may auto-hide and return
  when the pointer reaches an edge.
- **Provide View → Enter Full Screen with ⌃⌘F;** never jump into full screen
  on launch unless the window was full screen when last closed.
