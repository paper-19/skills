# Buttons

From HIG → Components → Buttons, read 2026-12-04, paraphrased.

A button starts an action that happens at once. It communicates through three
things: **style** (size, colour, shape), **content** (a symbol, a text label or
both) and **role** (a system-defined meaning that can change its look).
Toggles, pop-up buttons and segmented controls are related button-like
components with their own rules.

## Best practices

- **Leave room around every button** so it reads as separate from nearby
  content and is easy to hit. The general minimum hit region is **44×44 pt**
  (60×60 pt in visionOS), whatever the input: finger, pointer, eyes or remote.
- **Custom buttons always need a pressed state;** without one a button feels
  dead and people wonder whether the click registered.

## Style

- **Give the most likely action a prominent style,** which lets the system
  fill it with the accent colour. Keep it to **one or two prominent buttons
  per view**; more adds decision load.
- **Distinguish the preferred option by style, not size.** Same-size buttons
  read as one coherent set; mixed sizes side by side look muddled. Make the
  preferred one prominent and the others plainer.
- **Don't colour button labels like the content behind them.** Over colourful
  content, keep the default monochrome labels.

## Content

- **Make the purpose obvious** with a symbol, text or both. On macOS (and
  visionOS) a tooltip appears after a short hover; write it as a brief
  phrase saying what the button does.
- **Pair familiar actions with familiar icons,** for example
  `square.and.arrow.up` for sharing. Prefer existing or adapted SF Symbols.
- **Use text when a few words beat an icon.** Title-style capitalisation,
  ideally starting with a verb ("Add to Cart").

## Role

| Role | Meaning | Appearance |
|---|---|---|
| Normal | No special meaning | Standard |
| Primary | The default button, the likeliest choice | Accent colour |
| Cancel | Cancels the current action | Standard |
| Destructive | Can destroy data | System red |

- **Give the primary role to the likeliest choice.** It answers the Return
  key, and in a temporary view (sheet, alert, editable view) Return can then
  confirm and close it.
- **Never make a destructive button primary,** even if it's the likeliest
  choice. People press prominent buttons without reading them.

## macOS

### Push buttons

The standard Mac button. It can show text, a symbol, an icon, an image or text
plus image; it can be the default button and can be tinted.

- **Use a flexible-height push button only for tall content,** such as two
  lines of text or a tall icon. It shares the same corner radius and padding
  as a regular push button (`NSButton.BezelStyle.flexiblePush`).
- **Add a trailing ellipsis (…) when the button opens another window, view or
  app.** System-wide, the ellipsis means "more input follows".
- **Consider spring loading:** on a Magic Trackpad, people drag items onto
  the button and force click to activate it without dropping the items.

### Square (gradient) buttons

Act on a nearby view, such as adding or removing table rows.

- **Symbols or icons only, no text.** They can behave as push buttons,
  toggles or pop-up buttons.
- **Place them in or just beneath the view they affect,** never in the window
  frame: not in toolbars or status bars (use a toolbar item there).
- **Prefer SF Symbols,** which colour themselves correctly per state.
- **No introductory label;** proximity makes the purpose clear
  (`NSButton.BezelStyle.smallSquare`).

### Help buttons

Circular, fixed-size, with a question mark; opens app help.

- **Use the system help button** people already recognise.
- **Open the help topic for the current context,** or the top of the help
  book when nothing specific applies.
- **At most one help button per window.**
- **Inside a view, never in a toolbar or status bar,** and with no
  introductory text.
- **Where it goes:**

  | View style | Help button location |
  |---|---|
  | Dialog with dismissal buttons (OK, Cancel) | Lower corner opposite the dismissal buttons, vertically aligned with them |
  | Dialog without dismissal buttons | Lower-left or lower-right corner |
  | Settings window or pane | Lower-left or lower-right corner |

### Image buttons

Show an image, symbol or icon in a view; can act as push button, toggle or
pop-up button.

- **In a view, not the window frame;** in a toolbar use a toolbar item.
- **Pad about 10 px between image and button edges.** The (often invisible)
  button edges define the click area, so padding catches near-misses. Usually
  no system border (`isBordered`).
- **A label, if needed, goes below the button.**

## Other platforms, briefly

- **iOS, iPadOS:** a button can show an activity indicator, optionally with
  a changed label ("Checkout" → "Checking out…") for actions that take time.
- **visionOS:** buttons have visible backgrounds and play sounds. Icon-only
  buttons are circles, text buttons rounded rectangles or capsules, icon plus
  text capsules. Sizes: mini 28, small 32, regular 44, large 52, extra large
  64 pt. Centres at least 60 pt apart; white fill with black content is
  reserved for the toggled state; no custom hover effects.
- **watchOS:** inline buttons are capsules; prefer full-width primary
  buttons and equal heights in stacks.

## Applying it to a desktop data app (suggestions, not the HIG)

- **One accent-filled button per view at most,** for example Start in a
  new-job dialog; everything else uses the plain style.
- **Add/remove buttons for lists sit under the list as square buttons,** not
  in the toolbar.
- **Every icon-only control gets a tooltip** naming its action.
