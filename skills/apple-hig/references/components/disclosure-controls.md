# Disclosure controls

From HIG → Components → Disclosure controls, read 2026-12-04, paraphrased.

Disclosure controls show and hide information and functionality belonging to
a particular control or view.

## Best practices

- **Hide detail until it's relevant.** Keep the most-used controls at the top
  of the hierarchy, always visible, and tuck advanced options away by
  default. People find essentials fast without being swamped.

## Disclosure triangles

Shows and hides content tied to a view or a list of items: Keynote's
advanced export options, the Finder's folder hierarchy in list view.

| State | Triangle points |
|---|---|
| Collapsed (content hidden) | Inward from the leading edge |
| Expanded (content visible) | Down |

- Clicking toggles the state, and the view grows or shrinks to fit.
- **Give it a descriptive label** that names what is revealed, such as
  "Advanced Options".
- AppKit: `NSButton.BezelStyle.disclosure`.

## Disclosure buttons

Shows and hides functionality tied to one specific control, as in the macOS
Save sheet, where the button beside the Save As field expands the dialog
with full location browsing.

| State | Button points |
|---|---|
| Collapsed (content hidden) | Down |
| Expanded (content visible) | Up |

- Clicking toggles the state, and the view resizes to fit.
- **Place it next to the content it controls,** so the link between button
  and revealed options is obvious.
- **At most one disclosure button per view.** Several add complexity and
  confuse.
- AppKit: `NSButton.BezelStyle.pushDisclosure`.

## macOS

No extra macOS-specific guidance; both controls are native Mac controls.

## Other platforms, briefly

- **iOS, iPadOS, visionOS:** available through SwiftUI `DisclosureGroup`.
- Not supported in tvOS or watchOS.
