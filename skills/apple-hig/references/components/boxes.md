# Boxes

From HIG → Components → Boxes, read 2026-12-04, paraphrased.

A box sets apart a group of logically related information and controls. By
default it uses a visible border or background colour, and it can carry a
title.

## Best practices

- **Keep a box fairly small relative to its container.** As it approaches
  the size of the window, it stops signalling separation and crowds the rest
  of the content.
- **Use padding and alignment for sub-groups inside a box, not nested
  boxes.** A border is a strong visual element; boxes within boxes make the
  interface feel busy and cramped.

## Content

- **Add a short introductory title if it clarifies the contents.** The box
  already says "these belong together"; a title can say how, and helps
  VoiceOver users anticipate what's inside.
- **Title style:** a brief descriptive phrase in sentence-style
  capitalisation, no ending punctuation, except in a settings pane, where the
  title ends with a colon.

## macOS

- **The title sits above the box** by default.

## Other platforms, briefly

- **iOS, iPadOS:** boxes use the secondary and tertiary background colours by
  default.
- Not supported in tvOS or watchOS.
