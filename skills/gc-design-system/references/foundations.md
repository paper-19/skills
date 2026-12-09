# Foundations: tokens, colour, type, spacing, layout

GCDS foundations: https://design-system.canada.ca/en/foundations/ (French
https://design-system.canada.ca/fr/fondamentaux/). Values below are the installed 1.7.0 tokens; list or check any of
them with `gcds-lookup.mjs tokens <filter>` and `contrast <fg> <bg>`. A stylesheet linter rule that rejects hex,
named and `rgb()` colours, other font families and hand-picked sizes keeps your own CSS on the tokens.

## Contents
1. Tokens: three tiers
2. Colour
3. Contrast
4. Type
5. Spacing
6. Layout and breakpoints
7. Borders, radius, focus
8. CSS Shortcuts
9. Restyling a component
10. One theme

## 1. Tokens: three tiers

All tokens are CSS custom properties on `:root` in `gcds.css` (1,133 of them).
Name: `--gcds-` + category + role + state + property + scale (`--gcds-button-primary-default-background`).
- **Global** (semantic, for you): `--gcds-text-primary`, `--gcds-link-default`, `--gcds-bg-light`,
  `--gcds-border-default`, `--gcds-danger-text`, `--gcds-focus-border`, `--gcds-spacing-300`, `--gcds-font-h2`…
  Use these first, for their stated purpose.
- **Base** (the palette, not semantic): `--gcds-color-<blue|green|grayscale|purple|red|yellow>-<50…900>` in steps of
  50, plus `--gcds-color-blue-muted` (#26374a), `--gcds-color-blue-vivid` (#1354ec), `--gcds-color-black`,
  `--gcds-color-white`. Only when no global token fits (code colours, custom visuals). Tokens spell `color` and
  `grayscale`.
- **Component** (`--gcds-<component>-*`): belong to their component and change with it. Set them on the component to
  restyle it (§9); don't use them elsewhere.

Never hard-code a value a token holds: `var(--gcds-text-primary)`, not `#333`.

## 2. Colour

| Purpose | Token | Value | Use on / with |
| --- | --- | --- | --- |
| Main text | `--gcds-text-primary` | #333333 | white, or a background of shade 50 or lighter |
| Secondary text | `--gcds-text-secondary` | #595959 | white, shade 50 or lighter |
| Text on dark | `--gcds-text-light` | #ffffff | `--gcds-bg-dark`, `--gcds-bg-primary`, shade 700 or darker |
| Link | `--gcds-link-default` | #1f497a | white, `--gcds-bg-light` |
| Link hover | `--gcds-link-hover` | #1354ec | white |
| Visited link | `--gcds-link-visited` | #4b248f | white |
| Link on dark | `--gcds-link-light` | #ffffff | shade 700 or darker |
| Page background | `--gcds-bg-white` | #ffffff | text shade 700 or darker |
| Alternative background | `--gcds-bg-light` | #f2f2f2 | text shade 700 or darker |
| Dark background | `--gcds-bg-dark` | #333333 | `--gcds-text-light` |
| Highlight (Canada.ca blue) | `--gcds-bg-primary` | #26374a | `--gcds-text-light` |
| Borders, icons | `--gcds-border-default` | #8c8c8c | white (3.36:1: borders and icons, never text) |
| Danger | `--gcds-danger-text`, `-border`, `-background` | #b3192e | destructive actions, critical feedback only |
| Disabled | `--gcds-disabled-background`, `--gcds-disabled-text` | #d9d9d9, #808080 | disabled controls only |
| Focus | `--gcds-focus-background`, `-border`, `--gcds-focus-text` | #1354ec, #ffffff | focus only |
| Active (pressed) | `--gcds-active-background`, `--gcds-active-text` | #000000, #ffffff | (undocumented, used by `bg-active`) |

- Choose by purpose: focus tokens only for focus, danger only for destructive or critical, disabled only for disabled.
- Status colours (info, success, warning, danger) live in components (alert, notice, error message) that pair them
  with an icon and words. Colour never carries meaning alone.
- The h1's red bar (`--gcds-heading-h1-border-background`, #a62a1e) is Canada.ca's page-title mark.
- Canada.ca's own colour page (2018: links #284162, error #d3080c) predates the tokens; use the tokens.
- Canada.ca: white is the main background; on any other background, text needs **7:1** (WCAG AAA 1.4.6).

## 3. Contrast

WCAG 2.1 AA: 4.5:1 for text, 3:1 for large text (24px, or 18.66px bold) and for UI parts and graphics. Check any
pair with `gcds-lookup.mjs contrast <fg> <bg>` (token names without `--gcds-`, or hex).

| Pair | Ratio |
| --- | --- |
| `text-primary` on `bg-white` / `bg-light` | 12.63 / 11.29 |
| `text-secondary` on `bg-white` / `bg-light` | 7.00 / 6.26 |
| `link-default` on `bg-white` / `bg-light` | 9.16 / 8.18 |
| `link-hover`, `focus-border` on `bg-white` | 5.99 |
| `danger-text` on `bg-white` / `bg-light` | 6.78 / 6.06 |
| `text-light` on `bg-primary` / `bg-dark` | 12.15 / 12.63 |
| `border-default` on `bg-white` | 3.36 (UI only) |

Palette shades that reach 4.5:1 for text on white: blue 550 and darker, red 500, purple 400, green 700, yellow 700,
grayscale 550. Check every new pair, including against highlighted or tinted backgrounds (and 7:1 on non-white
backgrounds on Canada.ca).

## 4. Type

- **Lato** for headings (700; the stepper asks for 600), **Noto Sans** for text (300–700, with italics), **Noto Sans
  Mono** for code (400). Families: `--gcds-font-families-heading`, `-body`, `-monospace`, `-icons` (`gcds-icons`). No other fonts.
- Font shorthand tokens (`font: var(--gcds-font-h2)`), each with a `-mobile` twin used below 48em:

| Token | Desktop | Mobile (`-mobile`) |
| --- | --- | --- |
| `--gcds-font-h1` | 700 2.5625rem/117% Lato (41px) | 2.3125rem/119% (37px) |
| `--gcds-font-h2` | 2.4375rem/123% (39px) | 2.1875rem/125% (35px) |
| `--gcds-font-h3` | 1.8125rem/137% (29px) | 1.625rem/123% (26px) |
| `--gcds-font-h4` | 1.6875rem/133% (27px) | 1.5rem/133% (24px) |
| `--gcds-font-h5` | 1.5rem/133% (24px) | 1.375rem/127% (22px) |
| `--gcds-font-h6` | 1.375rem/145% (22px) | 1.25rem/140% (20px) |
| `--gcds-font-text` | 400 1.25rem/160% Noto Sans (20px) | 1.125rem/155% (18px) |
| `--gcds-font-text-small` | 1.125rem/155% (18px) | 1rem/150% (16px) |
| `--gcds-font-text-mono` | 400 1.25rem/160% Noto Sans Mono | 1.125rem/155% |

  Also `--gcds-font-sizes-*`, `--gcds-line-heights-*`, `--gcds-font-weights-{light,regular,medium,semibold,bold}`
  (300–700).
- Lines of text at most **65 characters** (`max-width: var(--gcds-text-character-limit)`, 65ch). Heading limits:
  `--gcds-heading-character-limit-h1` 31ch … `-h6` 57ch.
- Headings: a heading element for every heading, one h1, levels in order, distinct; heading tokens only on headings.
- Weights: two or three per area; bold sparingly for emphasis (many assistive technologies ignore weight); italics
  for legal references (*Accessible Canada Act*), other-language words and titles of works, short strings only;
  underline only for links.
- Base size 1.25rem (20px); the type and spacing scales are built on it.

## 5. Spacing

`--gcds-spacing-<n>`: n/100 × 8px. `0`, `25` (2px), `50` (4), `75` (6), `100` (8), `125` (10), `150` (12), `175`
(14), `200` (16), `225` (18), `250` (20), `300` (24), `350` (28), `400` (32), `450` (36), `500` (40), `550` (44),
`600` (48), `650` (52), `700` (56), `750` (60), `800` (64), … `1250` (100). Components take the bare number
(`margin-bottom="300"`); CSS takes the token (`margin-block-end: var(--gcds-spacing-300)`).
Smaller steps group related things; larger steps separate groups. Line things up vertically and horizontally.

## 6. Layout and breakpoints

- Page width: **71.25rem (1140px) maximum, 90% on small screens**, centred: `<gcds-container layout="page">`, or
  `width: 90%; max-width: var(--gcds-container-xl); margin-inline: auto`. The header and footer use the same width.
- Container tokens `--gcds-container-{xs 20rem, sm 30rem, md 48rem, lg 62rem, xl 71.25rem, full 100%}`.
- Breakpoints: components and the type tokens switch at **48em** (768px) and **64em** (1024px); write media queries
  mobile first (`@media (width >= 48em)`).
- Grid: 1 column on mobile, 6 at tablet, 12 at desktop (`gcds-grid`).
- Smaller screens: one column. French text is about 30% longer: leave room.

## 7. Borders, radius, focus

- Border widths `--gcds-border-width-{sm 0.0625rem, md 0.125rem, lg 0.25rem, xl 0.375rem}`; radius
  `--gcds-border-radius-{sm 0.125rem, md 0.375rem, lg 3rem, xl 100%}`; outline `--gcds-outline-width` (0.25rem).
- Focus, GCDS style: `outline: var(--gcds-outline-width) solid var(--gcds-focus-border)` with an offset; links and
  buttons swap to `--gcds-focus-background` with `--gcds-focus-text` and a white inner ring. Focus is always
  visible; never remove an outline without a replacement.

## 8. CSS Shortcuts

`@gcds-core/css-shortcuts` (1.2.0) is GCDS's optional stylesheet of a reset, element styles and utility classes built
on the tokens: `mb-300`, `p-200`, `d-flex`, `gap-300`, `bg-light`, `text-secondary`…, each with responsive variants
behind `xs:`, `sm:`, `md:`, `lg:` and `xl:` prefixes (`md:d-flex`). Docs: https://design-system.canada.ca/en/css-shortcuts/.
It suits a page built only from GCDS and your own markup. Know what it does before adding it to a page that has other
styles:
- **It's global.** `* {box-sizing: border-box; margin: 0; padding: 0}`, `ol, ul {list-style: none}`, heading and
  paragraph styles, an `h1:after` red bar on every `h1`, `a:visited:not(:focus)` purple, and table styles, on every
  element of the page, not just yours. Any other library or framework styles on the page lose their spacing, list
  markers and link colours.
- **It's big**: about 1.2 MB minified, every utility at every breakpoint.
- **It imports Google Fonts** and declares the icon font from the GCDS CDN, as `gcds.css` does (`setup.md` §4).
- Every token it carries is also in `gcds.css`, so tokens alone don't need it.

Without it: a GCDS component first (`components.md` §1), then your own CSS with tokens
(`margin-block-end: var(--gcds-spacing-300)`) for what no component covers (links in running text, lists, code,
plain tables, quotes).

## 9. Restyling a component

Components are shadow DOM: page CSS doesn't reach inside. Set the component's own tokens on it, an ancestor or
`:root`; they inherit through the shadow boundary:
```css
gcds-header { --gcds-header-margin: 0; }
```
`gcds-lookup.mjs props <tag>` lists its tokens. Change as little as possible; never restyle the signature, wordmark or
other mandatory elements. Grid and grid-col write some of their own tokens inline from attributes: use attributes.

## 10. One theme

GCDS has one light theme (dark mode is on its roadmap, not shipped). No `prefers-color-scheme` or
`[data-theme='dark']` styles; Canada.ca research found people trust a white background more than dark mode.
