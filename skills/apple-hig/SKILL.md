---
name: apple-hig
description: Design and review UI against Apple's Human Interface Guidelines — Foundations (accessibility, color, Dark Mode, typography, layout, materials, motion, icons, writing, privacy), keyboards and shortcuts, Patterns (settings, feedback, modality, loading, searching, undo, charting data, notifications, onboarding, help…) and macOS Components (the menu bar, menus, toolbars, sidebars, split views, windows, sheets, alerts, panels, popovers, tables, buttons, sliders, toggles, text fields, charts, progress indicators…). Use when designing, building, restyling or reviewing any screen, panel, control, colour, theme, icon, animation or piece of UI text in a macOS app, or when asked whether something "feels Apple", "is Mac-like" or follows the HIG.
---

# Designing to Apple's HIG

Source: Apple's Human Interface Guidelines
(<https://developer.apple.com/design/human-interface-guidelines>), read
2026-12-04: all 18 Foundations topics; Inputs → Keyboards; the 15 Patterns
and 40 Components that apply to a Mac app (iOS-, watchOS- and visionOS-only
pages were left out). These notes paraphrase it. Numbers and tables are
Apple's. Sections headed "Applying it to a desktop data app (suggestions, not
the HIG)" are not from Apple. When a detail matters for a decision, check the live
page: the HIG changes every year (Liquid Glass arrived in 2025).

**If the app isn't built with AppKit or SwiftUI** (for example GPUI,
Electron, Flutter, Qt or a game engine), the system can't adapt anything
automatically. Every behaviour the HIG says "the system gives you for free"
has to be built deliberately. Read each rule as "do what the system control
would do".

## The principles behind every topic

1. **Content first; controls defer.** The interface serves the content (the
   document, the data, the canvas). Chrome, branding and
   decoration recede. Use the accent colour sparingly, for primary actions,
   selection and status.
2. **Familiar beats novel.** Use standard placements, standard symbols,
   standard shortcuts and standard behaviour. A stylised UI is still easy to
   approach if it behaves the expected way. Never override system shortcuts.
3. **Hierarchy through order, alignment, grouping, size and weight.** The
   most important things go top and leading. Aligned means related; indented
   means subordinate. Group with space, containers or separators. Use
   progressive disclosure rather than showing everything.
4. **Never rely on one channel.** Colour is never the only signal: pair it
   with shape, an icon or text. Sound is never the only signal: pair it with
   something visual. Motion is never the only signal, and must be optional.
5. **Adapt to the person.** Support light and dark appearance (following the
   system), Increase Contrast, Reduce Transparency, Reduce Motion, larger
   text, keyboard-only use and VoiceOver.
6. **Colours and sizes come from roles, not values.** Use semantic colours
   (label, secondary label, separator, control, selected…), defined for light,
   dark and increased contrast. Never repurpose one: a separator colour is
   never text.
7. **Clear, plain, consistent words.** Use active verbs on buttons, no "we",
   blameless errors that say how to fix the problem, one capitalisation style
   per kind of element, and a consistent vocabulary.
8. **Respect people's data and attention.** Ask for access only when a
   feature needs it, and say why. Process data on the device. Don't autoplay,
   don't use time-boxed UI, and let people cancel animations.

## How to use this skill

- **Designing something new:** read the principles above, then the
  reference for each topic it touches, then design. Write down which rules
  shaped each decision.
- **Reviewing:** go through the checklist below. For each failure, cite the
  topic and say what the fix is.
- **Picking a number** (text size, control size, contrast, spacing): use the
  tables in the references, not memory.

| Topic | Reference |
|---|---|
| Accessibility: vision, hearing, mobility, speech, cognition | [references/accessibility.md](references/accessibility.md) |
| Color, Dark Mode, macOS semantic colours, accent colours | [references/color-and-dark-mode.md](references/color-and-dark-mode.md) |
| Typography: macOS text styles, tracking, minimum sizes | [references/typography.md](references/typography.md) |
| Layout: hierarchy, adaptability, macOS window rules | [references/layout.md](references/layout.md) |
| Materials (Liquid Glass, vibrancy) and Motion | [references/materials-and-motion.md](references/materials-and-motion.md) |
| Icons, SF Symbols, app icons, images | [references/icons-and-symbols.md](references/icons-and-symbols.md) |
| Writing, inclusion, branding, right-to-left | [references/writing-and-inclusion.md](references/writing-and-inclusion.md) |
| Privacy and permissions | [references/privacy.md](references/privacy.md) |
| visionOS-only topics (immersive experiences, spatial layout) | [references/visionos.md](references/visionos.md) |
| Keyboards: standard and reserved shortcuts, Full Keyboard Access, custom shortcuts | [references/keyboards.md](references/keyboards.md) |

**Patterns** (`references/patterns/`), one file each:

| Need | Files |
|---|---|
| Telling people what's happening | `feedback.md`, `loading.md`, `managing-notifications.md` |
| Interrupting, or not | `modality.md` |
| Preferences | `settings.md` |
| Data and files | `charting-data.md`, `file-management.md`, `entering-data.md`, `drag-and-drop.md`, `undo-and-redo.md`, `searching.md` |
| Starting and learning | `launching.md`, `onboarding.md`, `offering-help.md` |
| Window modes | `going-full-screen.md` |

**Components** (`references/components/`), one file each:

| Group | Files |
|---|---|
| Menus and actions | `the-menu-bar.md` (every standard menu and item, with shortcuts), `menus.md`, `context-menus.md`, `edit-menus.md`, `dock-menus.md`, `buttons.md`, `pop-up-buttons.md`, `pull-down-buttons.md`, `toolbars.md` |
| Navigation and search | `sidebars.md`, `search-fields.md`, `path-controls.md` |
| Presentation | `windows.md`, `sheets.md`, `alerts.md`, `panels.md`, `popovers.md`, `scroll-views.md` |
| Layout and organisation | `split-views.md`, `tab-views.md`, `lists-and-tables.md`, `outline-views.md`, `collections.md`, `disclosure-controls.md`, `boxes.md`, `labels.md` |
| Selection and input | `sliders.md`, `toggles.md`, `segmented-controls.md`, `steppers.md`, `text-fields.md`, `combo-boxes.md`, `pickers.md`, `color-wells.md` |
| Content and status | `charts.md`, `image-views.md`, `text-views.md`, `gauges.md`, `progress-indicators.md`, `notifications.md` |

Read a component's file before building or restyling that kind of control,
and the matching pattern before designing a flow (a new window, a
confirmation, a long task, a setting).

## macOS numbers to keep at hand

| What | Value |
|---|---|
| Body text | 13 pt (default), **10 pt minimum** |
| Contrast, text up to 17 pt | **4.5:1** (WCAG AA); aim for 7:1 for small text on custom colours |
| Contrast, 18 pt or larger, or bold text | 3:1 |
| Control size | 28×28 pt default, **20×20 pt minimum** |
| Padding around a bezelled control | about 12 pt |
| Padding around a borderless control | about 24 pt from its visible edges |
| Text enlargement to support | ideally up to 200 % (macOS has no Dynamic Type, so the app has to provide it) |
| Image scale factors | @1x and @2x |
| App icon | 1024×1024 px square; the system masks it to a rounded rectangle |

## Review checklist

**Accessibility**
- [ ] Text meets 4.5:1 (or 3:1 when large or bold) in every theme, light and dark, and with Increase Contrast on.
- [ ] No state, status or category is shown by colour alone.
- [ ] Every control is at least 20×20 pt and spaced enough to click without mistakes.
- [ ] Everything works from the keyboard. System shortcuts aren't overridden. Focus is visible.
- [ ] Custom controls and icons have accessibility labels.
- [ ] Nothing important auto-dismisses on a timer, or there's another way to reach it.
- [ ] Reduce Motion is honoured: fades instead of slides and zooms, no bounce, no blur animation.
- [ ] No sound-only cues.

**Colour and appearance**
- [ ] The app follows the system's light/dark setting by default, and still looks right if that changes while it's running.
- [ ] Colours come from semantic roles, with light, dark and increased-contrast values.
- [ ] Each colour means one thing everywhere (accent = interactive or selected; status colours = status).
- [ ] The accent is used sparingly: primary action, selection, badges.
- [ ] White content images are softened in dark mode.

**Typography**
- [ ] Sizes follow the macOS text-style ladder; nothing is below 10 pt.
- [ ] No Ultralight, Thin or Light weights at small sizes.
- [ ] Few typefaces. Hierarchy comes from size, weight and colour, and survives text scaling.
- [ ] Truncation is kept to a minimum, and truncated text can be read in full somewhere.

**Layout**
- [ ] The most important content is top and leading; related items are aligned and grouped.
- [ ] Controls are distinct from content.
- [ ] No critical controls at the very bottom edge of the window (on macOS, the bottom can end up off screen).
- [ ] The layout survives window resizing, from the minimum size to full screen, without losing features.
- [ ] Spacing is consistent and comes from shared metrics.

**Motion**
- [ ] Every animation has a purpose: feedback, orientation or status.
- [ ] Frequent interactions have no added motion; animations are brief and can be interrupted.

**Icons**
- [ ] One consistent icon family: size, stroke weight, detail and perspective.
- [ ] Icon weight matches the weight of adjacent text; icons are optically centred.
- [ ] Standard actions use their standard symbols (see the table in the icons reference).
- [ ] Icons are vectors (SVG or PDF), with no text unless essential.

**Writing**
- [ ] Buttons are verbs ("Export", not "OK, let's go"); no "we"; no "click here".
- [ ] Errors appear near the problem, don't blame, say how to fix it, and have no "oops".
- [ ] Empty states say what to do next and offer the button for it.
- [ ] Setting labels describe the "on" state; explanations are short.
- [ ] Terms and capitalisation are consistent across the app.

**Patterns and components**
- [ ] Every command is in the menu bar, including toolbar, context-menu and panel actions; unavailable items are disabled, not hidden.
- [ ] Alerts only for rare, consequential, unexpected problems, with buttons that name the action; status is shown in place instead.
- [ ] One modal at a time. Live adjustments people watch while making them go in a panel or inspector, not a sheet.
- [ ] Settings (⌘,) hold rarely changed, app-wide options; task options stay beside the task.
- [ ] Long work shows progress (determinate when the length is known) and can be cancelled (⌘. or Esc).
- [ ] Icon-only controls have a short, verb-first tooltip.
- [ ] Tables sort by column, columns resize, and the selection is clear.
- [ ] Sliders give live feedback, with exact entry nearby when precision matters.
- [ ] Charts: familiar types, labelled axes, consistent colours and marks wherever the same data appears, and an accessible description.

**Privacy**
- [ ] Permission is requested at the moment a feature needs it, with a specific, active-voice reason.
- [ ] Nothing personal leaves the device without a reason the person can see.

## Applying it in a codebase

- **Colours:** keep every colour in named roles (one module or theme file
  that defines each role for light, dark and increased contrast). Add a role
  rather than a literal. Back it with tests that check contrast for every
  bundled theme (4.5:1 for text) and readability under colour-blindness
  simulation, and extend them when a role carries text or status.
- **One meaning per colour:** accent (interactive, selected), ok (green),
  warning (yellow) and error (red) stay distinct from each other and from any
  domain colours; a test can enforce that they remain distinguishable.
- **Warnings and errors carry a shape:** one shared helper that draws a level
  with its icon (a triangle for a warning, a crossed circle for an error),
  used wherever a level is shown, never the colour alone.
- **Sizes shared by several places** live in one metrics module. Themes never
  change sizes.
- **Appearance:** the HIG advises against an app-only appearance setting. If
  the app offers themes, make "follow the system" (a light/dark pair) the
  default and a fixed theme an explicit opt-out. Observe the system's
  appearance changes while running, and verify a real switch in System
  Settings → Appearance. A pinned theme should also pin the window chrome,
  menus and dialogs; following the system clears it.
- **What AppKit would do for free:** a custom UI framework doesn't, so build
  it on purpose: keyboard focus rings, VoiceOver labels, Increase Contrast and
  Reduce Motion handling, larger text, and the standard shortcuts (⌘, for
  Settings, ⌘W, ⌘Q, ⌘F…). Say so when a design depends on one of them and it
  isn't there yet.
- **Capitalisation:** buttons, menu items, command-palette commands, panel
  names and message actions use **title case** ("Show in Finder", "Show
  Older"). Short words stay lowercase unless first: a, an, the, and, or, in,
  on, to, at, of. Everything else uses **sentence case**: setting and switch
  labels ("Save a backup every hour"), readout labels, section headings,
  message titles ("Can't open the file"), placeholders and explanations.
  Proper names keep their own case ("settings.json").
- **Section headings in panels:** one shared heading helper (semibold, text
  colour, the rows' size, space above). Never name a section the same as its
  panel.
- **Data-heavy views** (charts, plots, tables): the content is the point.
  Keep grid, labels and overlays quiet. Use colour for data and status, not
  decoration. Pair colour scales with labelled values.
