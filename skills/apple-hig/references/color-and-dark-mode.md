# Color and Dark Mode

From HIG → Foundations → Color (December 2025) and Dark Mode (August 2024), paraphrased.

## Color: best practices

- **One colour, one meaning.** If the brand or accent colour marks
  interactive things, don't also use it for text that isn't interactive.
- **Every colour works in light, dark and increased contrast.** A custom
  colour needs a light and a dark value, and an increased-contrast option for
  each that is *much* more distinct. Supply both even if the app ships in one
  appearance.
- **Test in different light.** Bright surroundings make colours look darker
  and muted; dark surroundings make them look brighter and more saturated.
  Test on several displays (True Tone, P3 versus sRGB profiles).
- **Artwork and translucency change nearby colours.** Adjust the colours
  around rich artwork. Maps, for example, goes dark in satellite mode.
- **If people pick colours,** use the system colour picker.

## Inclusive colour

- Never rely on colour alone to tell objects apart, show interactivity or
  carry essential information. Add labels or glyph shapes.
- Avoid combinations that colour-blind people can't tell apart, and avoid low
  contrast.
- Colour meanings differ between cultures (red is danger in some, good luck
  in others; white is grief in some places and purity in others).

## System colours

- **Don't hard-code system colour values:** they change between releases. Use the APIs.
- **Use dynamic colours by purpose, not appearance.** They're named for
  what they're for: backgrounds at levels of hierarchy, and foregrounds such
  as label, link and separator.
- **Never redefine a role:** don't use the separator colour as text, or the
  secondary label colour as a background.
- The named system hues are Red, Orange, Yellow, Green, Mint, Teal, Cyan,
  Blue, Indigo, Purple, Pink and Brown. Each has default and
  increased-contrast values for light and dark.

### macOS dynamic system colours (AppKit `NSColor`)

| Role | Used for |
|---|---|
| `labelColor` | text of primary content |
| `secondaryLabelColor` | subheadings, additional information |
| `tertiaryLabelColor` | less important than secondary |
| `quaternaryLabelColor` | watermark-level text |
| `textColor` / `textBackgroundColor` | document text and what's behind it |
| `placeholderTextColor` | placeholders in controls and text views |
| `linkColor` | links |
| `separatorColor` | separators between sections |
| `gridColor` | gridlines (for example, in tables) |
| `headerTextColor` | table header cells |
| `windowBackgroundColor` | window background |
| `underPageBackgroundColor` | behind a document's content |
| `controlBackgroundColor` | large elements such as a browser or table |
| `alternatingContentBackgroundColors` | alternating rows or columns |
| `controlColor` / `controlTextColor` | a control's surface and its text |
| `disabledControlTextColor` | text of an unavailable control |
| `selectedControlColor` / `selectedControlTextColor` | a selected control |
| `selectedContentBackgroundColor` | selected content in the key window |
| `unemphasizedSelectedContentBackgroundColor` | selected content in a window that isn't key |
| `selectedTextBackgroundColor` / `selectedTextColor` | text selection |
| `unemphasizedSelectedText…` | text selection in a window that isn't key |
| `alternateSelectedControlTextColor` | text on a selected row in a list or table |
| `selectedMenuItemTextColor` | a selected menu item |
| `controlAccentColor` | the accent colour the person chose in System Settings |
| `keyboardFocusIndicatorColor` | the keyboard focus ring |
| `findHighlightColor` | the find indicator |
| `highlightColor` / `shadowColor` | the virtual light source and cast shadows |
| `windowFrameTextColor` | title bar text |

**The pattern to copy in a custom palette:**
- four levels of label;
- separate roles for separator and grid;
- distinct selected states for the key window and for windows that aren't
  key (unemphasized);
- a focus-ring colour;
- alternating row backgrounds.

### App accent colour (macOS 11+)

An app can set its own accent for buttons, selection and sidebar icons. The
system uses it only when the person's accent setting is "multicolor". Any
other choice replaces the app's accent throughout, except for a sidebar icon
with a fixed colour that carries meaning.

## Liquid Glass and colour (2025+)

- Glass has no colour of its own; it takes colour from what's behind it.
  Tint it sparingly, like stained glass, only for emphasis such as a primary
  action or status.
- To emphasise a primary action, colour the button's **background**, not its
  symbol or label. Don't tint several controls.
- Over colourful content, keep toolbars monochrome, or choose an accent that
  stands apart. In apps whose content is mostly monochrome, the brand colour
  works as the accent.
- Keep the resting state legible, such as the top of a scroll view, even if
  colourful content scrolls under the controls later.

## Colour management

- Embed colour profiles. sRGB is accurate on most displays.
- Wide colour (Display P3) enriches photos and data. Export as 16-bit PNG.
  Similar P3 colours can merge on sRGB, and P3 gradients can clip, so provide
  per-colour-space variants where it matters.

## Dark Mode

- **Respect the system setting.** Avoid an app-only appearance setting: it
  adds a second switch, and people may think the app is broken when it
  ignores the system. The system may switch automatically during the day,
  while the app is running.
- **Look good in both appearances,** including with Increase Contrast and
  Reduce Transparency on, separately and together. Dark text on dark
  backgrounds is the usual failure.
- **Rare exception:** media-viewing apps may be dark-only, so the UI recedes.
- **Dark palettes aren't inversions.** Backgrounds are dimmer and foregrounds
  brighter, but some colours don't invert.
- **Contrast:** at least 4.5:1, and **aim for 7:1** for custom
  foreground/background pairs, especially small text.
- **Soften white backgrounds:** darken content images with white backgrounds
  slightly, so they don't glow.
- **Icons:** symbols adapt automatically. Custom icons may need separate
  light and dark versions (a full moon may need an outline on light; an oil
  drop may need an edge on dark).
- **Text:** use the system label colours and system text views.
- **iOS:** "base" backgrounds are dimmer and "elevated" ones brighter, for
  layers in front (popovers, sheets).
- **macOS desktop tinting:** with the Graphite accent, window backgrounds pick
  up the desktop picture's colour. Give custom components with a visible
  background a little transparency, but only in their neutral state. Never
  make coloured states transparent, or their colour will shift.
