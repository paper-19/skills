# Scroll views

From HIG → Components → Scroll views, read 2026-12-04, paraphrased.

A scroll view lets people move content that's larger than the view,
vertically or horizontally. It has no appearance of its own, but can show a
translucent scroll indicator, usually once scrolling starts. On macOS (and
iOS, iPadOS, visionOS, watchOS) the indicator shows whether the visible
content is near the start, middle or end.

## Best practices

- **Support the standard scrolling gestures and keyboard shortcuts.** People
  expect system scrolling everywhere. Custom scrolling must keep the familiar
  elastic behaviour.
- **Make it obvious that content scrolls,** since indicators aren't always
  visible. Showing partial content at an edge hints there's more beyond it.
- **Don't nest scroll views with the same orientation;** the result is
  unpredictable and hard to control. A horizontal scroller inside a vertical
  one (or vice versa) is fine.
- **Consider page-by-page scrolling** where it suits the content. A page is
  usually the view's current height or width; subtract an overlap unit (a
  line of text, a row of glyphs, part of an image) so people keep context
  (`PagingScrollTargetBehavior`).
- **Scroll automatically only to help people find their place,** when
  relevant content is out of view:
  - an operation selects content or moves the insertion point somewhere
    hidden, such as a search match: bring it into view;
  - people start typing while the insertion point is off screen: scroll back
    to it;
  - the pointer goes past the edge during a drag selection: follow the
    pointer;
  - people select something, scroll away, then act on it: scroll the
    selection back into view first.

  In every case, **scroll only as far as needed;** if part of a selection is
  visible, that may be enough.
- **If you support zoom, set sensible minimum and maximum scales.** Zooming
  text until one character fills the screen rarely makes sense.

## Scroll edge effects

On macOS, iOS and iPadOS a scroll edge effect separates floating interface
elements, such as toolbars, from the content scrolling behind them. Custom
bars may need it added by hand, and its style can be changed from automatic
to hard or soft.

- **Prefer the automatic style.** It gives a more opaque separation for busy
  top toolbars, text outside Liquid Glass controls, and pinned table headers.
  If you choose soft, test legibility in many contexts.
- **Use it only where a scroll view sits behind floating elements.** It isn't
  decoration and doesn't dim or block like an overlay; it keeps controls
  distinct.
- **One per view.** In split views each pane may have its own; keep their
  heights consistent so they line up (`NSScrollEdgeEffectStyle`).

## macOS

- **On the Mac the indicator is called a scroll bar.**
- **Small or mini scroll bars suit cramped panels** that share the screen
  with other windows. If you shrink them, use the same control size for
  everything in that panel.

## Other platforms, briefly

- **iOS, iPadOS:** with paged scrolling, a page control can replace the
  scroll indicator on that axis (not both).
- **tvOS:** no indicators; the system scrolls to keep focus visible.
- **visionOS:** small fixed indicator at the trailing edge or bottom centre,
  with a jog-bar mode; optional Look to Scroll for reading views, applied
  consistently and not to dense or control-heavy views.
- **watchOS:** prefer vertical scrolling with the Digital Crown; tab views give
  paged scrolling.

## Applying it to a desktop data app (suggestions, not the HIG)

- **Charts and canvases are zoomable views, not free scrollers:** clamp
  zoom to meaningful data ranges.
- **Lists and logs auto-scroll only when needed,** for example to reveal the
  newest entry when the user is already at the end, never yanking them away
  from where they've scrolled.
- **Under a translucent toolbar, use the automatic scroll edge effect** so
  controls stay legible over moving content.
