# Typography

From HIG → Foundations → Typography, paraphrased. The tables are Apple's.

## Legibility

- Follow each platform's default and minimum sizes, for system and custom
  fonts. On macOS that's 13 pt and 10 pt.
- Test legibility in real conditions. If text is hard to read, make it
  larger, raise its contrast, or switch to a font designed for legibility.
- **Avoid light weights.** Use Regular, Medium, Semibold or Bold. Ultralight,
  Thin and Light are hard to read, especially when small.

## Hierarchy

- Show importance with **weight, size and colour**, and keep that hierarchy
  when the text size changes.
- **Few typefaces,** even in a customised UI. Too many hide the hierarchy and
  look inconsistent.
- **Prioritise when text grows:** people enlarge text to read the content,
  not necessarily every label. Tab titles can stay put.

## System fonts

- **San Francisco (SF):** a sans serif, in SF Pro, SF Compact, SF Mono,
  scripts such as Arabic, Armenian, Georgian and Hebrew, and rounded variants.
  **New York (NY)** is a serif that pairs with SF.
- Both are variable fonts with **dynamic optical sizes**, so the glyph
  design adapts to the point size. Weights range from Ultralight to Black, and
  SF also comes in Condensed and Expanded widths.
- SF Symbols use the same weights, so symbols match adjacent text exactly.
- **Text styles** combine a weight, size and leading for each role. Use them.
  For extra levels, use symbolic traits (bold, loose or tight leading).
  - Loose leading suits wide columns and long passages.
  - Tight leading suits height-constrained rows, **but not for 3 or more lines**.
- Don't bundle the system fonts; reference them through the API.
- In mockups, the running app adjusts tracking per size automatically, so
  apply the tracking table to match it.

## Custom fonts

Make sure they're legible at the minimum sizes, and implement Bold Text and
text scaling yourself. A common pattern is a brand font for headlines with
the system font for body text and captions.

## Text sizes (Dynamic Type elsewhere; the app's own scaling on macOS)

- The layout adapts to every size: test at the largest.
- Meaningful icons grow with the text.
- **Minimise truncation:** let labels wrap. Don't truncate in scrolling
  areas unless the full text can be opened.
- At large sizes, stack items that sat side by side (text above the secondary
  items) and use fewer columns.
- Keep primary elements at the top even at huge sizes.

## macOS

- SF Pro is the system font. **macOS doesn't support Dynamic Type.**
- To match standard controls, use the dynamic system font variants:

  | Variant | AppKit |
  |---|---|
  | Control content | `controlContentFont(ofSize:)` |
  | Label | `labelFont(ofSize:)` |
  | Menu | `menuFont(ofSize:)` |
  | Menu bar | `menuBarFont(ofSize:)` |
  | Message | `messageFont(ofSize:)` |
  | Palette | `paletteFont(ofSize:)` |
  | Title | `titleBarFont(ofSize:)` |
  | Tool tips | `toolTipsFont(ofSize:)` |
  | Document text | `userFont(ofSize:)` |
  | Monospaced document text | `userFixedPitchFont(ofSize:)` |
  | Bold system font | `boldSystemFont(ofSize:)` |
  | System font | `systemFont(ofSize:)` |

### macOS built-in text styles

| Style | Weight | Size (pt) | Line height (pt) | Emphasized weight |
|---|---|---|---|---|
| Large Title | Regular | 26 | 32 | Bold |
| Title 1 | Regular | 22 | 26 | Bold |
| Title 2 | Regular | 17 | 22 | Bold |
| Title 3 | Regular | 15 | 20 | Semibold |
| Headline | Bold | 13 | 16 | Heavy |
| Body | Regular | 13 | 16 | Semibold |
| Callout | Regular | 12 | 15 | Semibold |
| Subheadline | Regular | 11 | 14 | Semibold |
| Footnote | Regular | 10 | 13 | Semibold |
| Caption 1 | Regular | 10 | 13 | Medium |
| Caption 2 | Medium | 10 | 13 | Semibold |

Nothing goes below 10 pt. Body and Headline are both 13 pt, so headings
within a panel come from **weight**, not size.

### macOS tracking (SF Pro)

| Size (pt) | Tracking (1/1000 em) | Tracking (pt) |
|---|---|---|
| 6 | +41 | +0.24 |
| 7 | +34 | +0.23 |
| 8 | +26 | +0.21 |
| 9 | +19 | +0.17 |
| 10 | +12 | +0.12 |
| 11 | +6 | +0.06 |
| 12 | 0 | 0.0 |
| 13 | −6 | −0.08 |
| 14 | −11 | −0.15 |
| 15 | −16 | −0.23 |
| 16 | −20 | −0.31 |
| 17 | −26 | −0.43 |
| 18 | −25 | −0.44 |
| 20 | −23 | −0.45 |
| 22 | −12 | −0.26 |
| 24 | +3 | +0.07 |
| 26 | +8 | +0.22 |
| 28 | +14 | +0.38 |
| 32 | +13 | +0.41 |

In short: small text is tracked out, 12 pt is neutral, and 13–22 pt are
tracked in. A non-SF font won't need these exact values, but the direction
holds.

## Other platforms, briefly

- **iOS and iPadOS:** SF Pro, with Dynamic Type from xSmall to xxxLarge plus
  AX1–AX5.
- **visionOS:** bolder body and title styles; prefer 2D text; maximise
  contrast with the glass; bold text without a backing surface; billboard
  labels in 3D space.
- **watchOS:** SF Compact (Rounded in complications).
