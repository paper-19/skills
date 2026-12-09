# Panels

From HIG → Components → Panels, read 2026-12-04, paraphrased.

On macOS a panel usually floats above the app's other windows and offers
supplementary controls, options or information for the active window or
current selection. It looks less prominent than a main window. A dark,
translucent HUD style exists for heads-up use. Other platforms use a modal
view for this instead.

## Best practices

- **Use a panel for quick access to important controls or information**
  about the content being worked on, such as settings for the selected item.
- **Consider a panel for an inspector,** which shows details of the current
  selection and updates as the selection changes. An **Info window**, whose
  contents stay fixed when selection changes, is a regular window, not a
  panel. A split-view pane is another home for an inspector.
- **Prefer simple, direct adjustment controls** such as sliders and steppers.
  Avoid text entry and selecting items to act on, which take several steps.
- **Give it a short noun title** (or a title-case noun phrase): it needs a
  title bar so people can move it. Familiar examples: "Fonts", "Colors",
  "Inspector".
- **Show and hide with the app:** when the app becomes active, bring all its
  open panels to the front, whichever window opened them; when it's
  inactive, hide them all.
- **Keep panels out of the Window menu's window list.** Show/hide commands for
  panels in the Window menu are fine.
- **Usually no minimise button;** panels appear when needed and vanish when
  the app is inactive.
- **Refer to panels by title, not as "panel".** Menu items read "Show
  Fonts", "Show Colors", "Show Inspector". In help, use the title alone or add
  "window" where clearer ("Fonts window").

## HUD-style panels

Same role as a standard panel, but dark and translucent. Suited to visual or
immersive apps such as media editing or a full-screen slideshow; QuickTime
Player uses one to show inspector information without hiding much content
(`hudWindow`).

- **Prefer standard panels.** A HUD without a clear reason confuses, and it
  may not match the current appearance setting. Use one only:
  - in a media-oriented app showing movies, photos or slides;
  - when a standard panel would obscure essential content;
  - when it needs no controls (apart from disclosure triangles, most system
    controls don't match the HUD look).
- **Keep one style across modes:** if full screen uses a HUD, keep it when
  leaving full screen.
- **Use colour sparingly;** small touches of high-contrast colour for key
  information are enough.
- **Keep HUDs small** and never let one cover or compete with the content it
  adjusts.

## macOS

- Panels are macOS-only; iOS, iPadOS, tvOS, visionOS and watchOS don't
  support them.

## Applying it to a desktop data app (suggestions, not the HIG)

- **A floating inspector or a docked inspector pane** both fit; whichever is
  used, it follows the selection (row, marker, item).
- **Favour sliders and steppers** for continuous parameters over text entry
  in floating panels.
- **A small HUD over a full-screen chart or canvas** is a legitimate HUD
  use: readouts only, minimal colour.
