# Pop-up buttons

From HIG → Components → Pop-up buttons, read 2026-12-04, paraphrased.

A pop-up button opens a menu of mutually exclusive options. Once people pick
one, the menu closes and the button usually updates to show the current
choice.

## Best practices

- **Use it for a flat list of mutually exclusive options or states** that
  affect the content or the surrounding view.
- **Use a pull-down button instead** when you need to offer actions, allow
  multiple selection, or include a submenu.
- **Provide a sensible default:** until people choose, the button shows the
  default item, so pick what most people want.
- **Make the options predictable without opening it,** through an
  introductory label or a button label that describes its effect.
- **Good when space is tight** and the options needn't be visible all the
  time; a pop-up button can hold a wide range of choices compactly.
- **Add a Custom… option if needed** for occasional extra settings, rather
  than cluttering the interface with rarely used controls. Explanatory text
  can go below the list.

## macOS

- No extra considerations; the rules above apply in full. Pop-up buttons are
  the standard Mac control for picking one value from a set.

## Other platforms, briefly

- **iPadOS:** inside a popover or modal view, a pop-up button can replace a
  disclosure row for a small, well-defined set of options.
- Not supported in tvOS or watchOS.

## Applying it to a desktop data app (suggestions, not the HIG)

- **Good fits:** mode, units, resolution, output device, each with a label
  ("Mode:") and a sensible default.
- **Not for actions:** "Export…" or "Add Bookmark" belong in a pull-down
  button or a plain button.
