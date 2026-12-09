# Toolbars

From HIG → Components → Toolbars, read 2026-12-04, paraphrased.

A toolbar gives quick access to frequent commands, controls, navigation and
search. It is one or more groups of controls in a row along the top (or
bottom) edge of a view. It holds three kinds of content: the **title** of
the current view, **navigation** (back, forward, search) and **actions** (bar
items such as buttons and menus). A tab bar, by contrast, only switches
between areas of an app.

## Best practices

- **Choose items deliberately;** each must be distinguishable and easy to
  hit. Decide which items move to the overflow menu as the window narrows.
- **Don't build your own overflow menu.** macOS and iPadOS add one
  automatically when items no longer fit; avoid layouts that overflow at
  the default size.
- **A More menu is a last resort** for lower-priority actions; try to fit
  everything in the toolbar first.
- **Let people customise the toolbar** on macOS and iPadOS, especially in apps
  with many or advanced items, or that people use for long sessions.
- **Minimise custom toolbar backgrounds and tinted controls;** they fight the
  system's background effects. Let the content layer shape the look and use
  a scroll-edge effect (`ScrollEdgeEffectStyle`) to separate bar from
  content.
- **Don't colour item labels like the content behind them;** over colourful
  content, keep the default monochrome look.
- **Use standard components,** whose corner radii are concentric with the
  bar's corners. Custom components must be concentric too.
- **Optionally hide toolbars for distraction-free work,** contextually, with a
  reliable way to bring them back.

## Titles

- **Give each window a useful title** that confirms location and tells
  windows apart. Leave it empty if truly redundant (Notes omits it with one
  window, but titles separate windows by their first line).
- **Never use the app name as a title;** it says nothing about the content.
- **Keep it short:** a word or short phrase, **under 15 characters**, leaving
  room for controls.

## Navigation

A navigation toolbar sits at the top of the window and often includes a
search field.

- **Use the standard Back and Close buttons** with their standard symbols,
  not text labels saying "Back" or "Close". A custom version must look and
  behave the same and be used consistently.

## Actions

- **Offer actions that support the main tasks,** the likeliest commands
  first (or those tied to the most important objects).
- **Make every item's meaning obvious.** Prefer simple, familiar symbols over
  text, except for actions symbols don't express well (such as Edit).
- **Use system symbols without borders.** The section is already a visible
  container and the system draws hover and selection states.
- **Mark one key action (Done, Submit) with the `.prominent` style,** on the
  trailing side. Only one.

## Item groupings

| Area | Contents | Customisable? |
|---|---|---|
| Leading edge | Back, sidebar toggle, then the view title; optionally a document menu (Duplicate, Rename, Move, Export) | No, always available |
| Centre | Common useful controls; the title if not on the leading edge | Yes on macOS and iPadOS; collapses into the overflow menu as the window shrinks |
| Trailing edge | Must-stay items, inspector toggles, optional search field, the More menu, the primary action (Done) | Visible at every window size |

- **Pin items to leading, centre or trailing,** and add space between items
  as needed.
- **Group by function and frequency,** as Keynote does with presentation,
  playback and insertion groups.
- **Give navigation and critical actions (Done, Close, Save) their own
  distinct, familiar groups.**
- **Keep groupings and placement consistent across platforms.**
- **Aim for at most three groups.** More looks cluttered even on a Mac.
- **Separate text-labelled actions.** A text button next to a symbol can look
  like one combined control, and adjacent text buttons can run together;
  insert fixed space between them.

## macOS

- **The toolbar lives in the window frame at the top,** below or merged with
  the title bar. The window title can sit inline with controls, and toolbar
  items have no bezel.
- **Every toolbar item must also be a menu bar command.** People can hide or
  customise the toolbar, so it can't be the only route. The reverse isn't
  true: not every menu command deserves toolbar space.

## Other platforms, briefly

- **iOS:** only the essentials in the main area plus a More menu; large
  titles that shrink on scroll.
- **iPadOS:** a toolbar and tab bar can share the top row.
- **visionOS:** toolbar along the bottom of the window, never vertical; keep
  windows at least as wide as the toolbar; avoid pull-down menus in it.
- **watchOS:** toolbar buttons in the top corners or bottom, or a scrolling
  button revealed by scrolling up.

## Applying it to a desktop data app (suggestions, not the HIG)

- **Leading:** sidebar toggle and title (the current document, source or
  session, not the app name). **Centre:** the primary run/stop and view
  controls, user customisable. **Trailing:** inspector toggle and search.
- **Every toolbar control has a menu bar twin** with the same name and
  shortcut.
