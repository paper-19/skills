# Layout

From HIG → Foundations → Layout (September 2026), paraphrased.

A consistent layout that adapts to sizes and window states helps people
understand and enjoy the app. Familiar relationships between controls and
content let people discover features right away.

## Visual hierarchy

- **Order by importance:** people read top to bottom and leading to
  trailing, so the most important items go near the top and leading edge.
  Standard components flip for right-to-left.
- **Align to make things scannable; indent for hierarchy.** People assume
  aligned items are related and indented ones are subordinate.
- **Group related items** with negative space, container shapes or separator
  lines.
- **Progressive disclosure:** use disclosure triangles, menus, nested views
  and scrolling sections, rather than showing every option at once.
- **Distinguish controls from content.** With Liquid Glass, controls float on
  their own layer. Instead of a solid band under controls, use a scroll-edge
  effect. Full-window background content extends under sidebars, toolbars and
  tab bars. If an inspector or sidebar would cover important art, a
  background extension effect mirrors and blurs the art beneath it.

## Adaptability

- Handle different screen sizes, aspect ratios, resizable windows, external
  displays, text-size changes and locale (direction, date and number
  formats, text length).
- **Adapt gracefully and consistently.** People expect the experience to
  stay familiar when they resize, rotate or move to another display. Respect
  safe areas, margins and layout guides.
- Even a fixed-orientation design must resize well.
- **Be ready for larger text:** side-by-side views may need to stack, rows
  to grow, and single-line rows to wrap.
- **Test the extremes first:** the largest and smallest layouts, other
  locales and text sizes.
- **Background art:** keep its aspect ratio and scale it to fill. Windows can
  be very wide or very tall, so extend the art beyond the usual visible area.

## Size classes (iOS and iPadOS, and the principle everywhere)

- Decide the layout from **available space**, not device type or orientation.
- Consider every combination.
- **Keep functionality the same as space changes.** More space can show
  more, for example a sidebar instead of a tab bar, or items out of an
  overflow menu. Less space mustn't remove features, only tuck them away.
- Keep the layout recognisable to the platform when resized.

## Guides and safe areas

Layout guides give standard margins and readable text widths. Safe areas keep
content clear of hardware features and of bars inside the window.

## macOS

- **Avoid controls or critical information at the bottom of a window:**
  people often drag windows so the bottom edge is off screen.
- Avoid content behind the camera housing at the top of the screen.

## Other platforms, briefly

- **tvOS:** inset 60 pt from the top and bottom and 80 pt from the sides.
  Pad focusable items, which grow when focused. Grids range from 2 to 9
  columns with 40 pt horizontal and at least 100 pt vertical spacing, and
  extra spacing for rows with titles. Keep spacing consistent and partly
  hidden content symmetric.
- **visionOS:** support resizing and centre content at large sizes. Use
  minimum and maximum sizes only to avoid broken layouts, never to stop
  resizing. Show 3D content in a window sparingly and inset. Put
  supplementary content in an adjacent window, not an ornament. Keep button
  centres at least 60 pt apart.
- **watchOS:** at most three glyph buttons or two text buttons in a row.

## Translating to a desktop data app

- **One primary focus per workspace** (the main chart, canvas or document,
  or a library grid). Docks and inspectors stay secondary.
- **Spacing comes from a small set of shared metrics,** defined in one
  place in the codebase, not per-widget numbers.
- **Panels grouped by kind:** controls, readouts, lists. Lists get width for
  real columns.
- **Resizing never removes a feature.** Docks collapse, and their contents
  stay reachable through toggles, menus and a command palette.
