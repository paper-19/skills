# Collections

From HIG → Components → Collections, read 2026-12-04, paraphrased.

A collection manages an ordered set of items in a customisable, highly visual
layout. It suits image-based content best.

## Best practices

- **Prefer the standard row or grid layout.** People expect a horizontal row
  or a grid; a custom layout can confuse or call attention to itself.
- **Use a table instead for text.** Text is quicker to scan and digest in a
  scrolling list.
- **Make items easy to reach and choose.** If getting to an item is hard,
  people give up. Pad around images so focus and hover effects stay visible
  and items don't overlap.
- **Add custom interactions only when needed.** Standard interactions cover
  selecting, editing and scrolling; add gestures only if the app requires
  them.
- **Animate insertions, deletions and reordering** to give feedback; standard
  animations exist and custom ones are allowed.

## macOS

No extra macOS-specific guidance.

## Other platforms, briefly

- **iOS, iPadOS:** be cautious with dynamic layout changes; make them easy to
  follow, and avoid changing layout while people are using it unless they
  asked for it. (A sound rule on the Mac too.)
- Not supported in watchOS.
