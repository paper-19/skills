# Toggles

From HIG → Components → Toggles, read 2026-12-04, paraphrased.

A toggle chooses between two opposing states, such as on and off, with a
distinct look for each. Styles include switch and checkbox, used differently
per platform. Every platform also supports buttons that act as toggles by
changing appearance with state (`ToggleStyle`).

## Best practices

- **Use a toggle for two opposing values that affect the state of content or
  a view.** For other actions, such as picking from a list, use another
  component like a pop-up button.
- **Make clear what the toggle affects.** Context usually suffices; on macOS
  you can add a label describing the state it controls. A button acting as a
  toggle normally uses an interface icon for its purpose and changes its
  appearance (typically its background) with state.
- **Make the state difference obvious:** add or remove a fill, show or hide
  the background shape, or change inner detail such as a checkmark or dot.
  **Never rely on colour alone.**

## macOS

macOS offers switches, checkboxes and radio buttons.

- **Use them in the window body, not the window frame.** In particular, not
  in a toolbar or status bar.

### Switches

- **Prefer a switch for settings you want to emphasise.** It carries more
  visual weight than a checkbox, so it suits controlling more functionality,
  such as a whole group of settings rather than one.
- **In a grouped form, consider a mini switch for single-row settings.** Its
  height matches buttons and other controls, keeping rows a consistent
  height. For a hierarchy, use a regular switch for the main setting and mini
  switches for subordinate ones (`GroupedFormStyle`, `ControlSize`).
- **Don't swap existing checkboxes for switches.** If the interface already
  uses checkboxes, keep them.

### Checkboxes

A small square button: empty when off, checkmark when on, dash when
**mixed**. Usually titled on its trailing side; in an editable checklist it
may stand alone.

- **Use checkboxes, not switches, for a hierarchy of settings.** They align
  neatly and show grouping. Align along their leading edge and indent
  dependants to show which checkbox governs which.
- **More than two mutually exclusive options? Consider radio buttons,** each
  with its own label.
- **Introduce a group with a label if the relationship isn't clear;** align
  the label's baseline with the first checkbox.
- **Show state accurately.** A parent checkbox that turns several children on
  or off shows **mixed** when the children differ (an "all styles" box over
  bold, italic and underline). AppKit: `allowsMixedState`.

### Radio buttons

A small circular button followed by a label, typically in groups of **two to
five**, for mutually exclusive choices. Selected is a filled circle,
deselected an empty one. A mixed state (dash) exists but is rarely useful;
use a checkbox if you need to show mixed state.

- **Use radio buttons for mutually exclusive options;** use checkboxes when
  several can be chosen.
- **Don't list too many.** Beyond about **five** options, use something like a
  pop-up button.
- **For one on/off setting, prefer a checkbox.** Its checkmark reads more
  clearly than a lone radio button. In rare cases where a checkbox can't
  express the two states, use a pair of radio buttons labelled with each
  state.
- **Horizontal layout: use consistent spacing,** measured from the longest
  label and applied to all.

## Other platforms, briefly

- **iOS, iPadOS:** switches belong only in list rows (the row gives context,
  so no label); change the default green only if needed and keep contrast;
  outside lists use a toggling button with an icon and no explanatory label.
