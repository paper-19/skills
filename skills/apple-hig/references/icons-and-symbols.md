# Icons, SF Symbols, app icons and images

From HIG → Foundations → Icons, SF Symbols, App icons and Images, paraphrased.

## Interface icons (glyphs)

An interface icon expresses **one concept** people understand instantly.
Glyphs use simple shapes and touches of colour, unlike the rich detail of app
icons.

- **Recognisable and highly simplified,** using familiar metaphors tied
  directly to the action or content.
- **Visually consistent across the app:** the same size, level of detail,
  stroke weight and perspective, whether custom or system. Adjust dimensions
  so icons of different visual weight look equal.
- **Match the weight of adjacent text,** unless one is meant to stand out.
- **Optical alignment:** asymmetric icons (for example a download arrow,
  heavy at the bottom) look off when centred geometrically. Build padding
  into the asset so geometric centring gives optical centring.
- **Selected states:** provide one only when the standard component doesn't
  derive it.
- **Inclusive:** gender-neutral figures; nothing culture-bound.
- **Text in icons** only when essential (formatting icons, for example), and
  localised. Represent passages of text abstractly, and flip them for
  right-to-left.
- **Vector formats** (PDF or SVG) scale automatically. PNG needs every scale.
- **Accessibility labels** for every custom icon.
- **No replicas of Apple hardware.**

### Standard symbols for common actions

| Action | SF Symbol |
|---|---|
| Cut | `scissors` |
| Copy | `document.on.document` |
| Paste | `document.on.clipboard` |
| Done | `checkmark` |
| Cancel, deselect | `xmark` |
| Delete | `trash` |
| Undo / Redo | `arrow.uturn.backward` / `arrow.uturn.forward` |
| Compose | `square.and.pencil` |
| Duplicate | `plus.square.on.square` |
| Rename | `pencil` |
| Move to (folder) | `folder` |
| Attach | `paperclip` |
| Add | `plus` |
| More | `ellipsis` |
| Select | `checkmark.circle` |
| Search | `magnifyingglass` |
| Find | `text.page.badge.magnifyingglass` |
| Filter | `line.3.horizontal.decrease` |
| Share, export | `square.and.arrow.up` |
| Print | `printer` |
| Account, user | `person.crop.circle` |
| Like / Dislike | `hand.thumbsup` / `hand.thumbsdown` |
| Bring to front / Send to back | `square.3.layers.3d.top.filled` / `…bottom.filled` |
| Bring forward / Send backward | `square.2.layers.3d.top.filled` / `…bottom.filled` |
| Alarm, archive, calendar | `alarm`, `archivebox`, `calendar` |
| Bold, italic, underline | `bold`, `italic`, `underline` |
| Align left, center, justified, right | `text.alignleft`, `text.aligncenter`, `text.justify`, `text.alignright` |

Even with a non-SF icon set (for example in an app drawn by a custom UI
framework rather than AppKit or SwiftUI), use these **metaphors**
for these actions.

### macOS document icons

- The traditional icon is a sheet of paper with its top-right corner folded.
- It's built from a background fill, a centre image and a short term. The
  centre image is half the canvas size, with about a 10 % margin, so it fills
  about 80 %.
- It can be as small as 16×16 px, so simplify the small versions.
- Keep the top-right corner clear.
- The term defaults to the file extension (shown in capitals). Give a better
  word for unfamiliar extensions.
- Sizes: 16, 32, 128, 256 and 512 pt, each at @1x and @2x.

## SF Symbols

- Thousands of symbols that align with San Francisco at every weight and
  size. Availability depends on the OS version. **Don't use them in app
  icons or logos.**
- **Rendering modes:** monochrome (one colour); hierarchical (one colour at
  different opacities per layer); palette (a colour per layer); multicolor
  (intrinsic meaning colours, such as a green leaf or red for data loss).
  Check that the chosen mode is legible at the size and background used.
- **Gradients** (SF Symbols 7+) look best large.
- **Variable colour** shows a changing quantity (strength, capacity)
  across layers at thresholds, for example signal or volume waves. Use it for
  **change, not depth**; use hierarchical for depth.
- **Weights and scales:** nine weights matching SF, and small, medium and
  large scales relative to cap height. Change the scale to change emphasis
  without breaking weight matching.
- **Variants:**
  - outline (the default beside text, in toolbars and lists);
  - fill (emphasis and selection, iOS tab bars);
  - slash (unavailable);
  - enclosed in a circle or square (more legible small);
  - script-specific variants.
- **Animations:**
  - appear and disappear;
  - bounce (an action happened);
  - scale (persistent emphasis);
  - pulse (ongoing activity, opacity);
  - variable colour (progress or activity: connecting, broadcasting);
  - replace (state change: down-up, up-up for forward progress, off-up);
    Magic Replace for related shapes;
  - wiggle (calls attention to a change);
  - breathe (ongoing, such as recording);
  - rotate (working);
  - draw on and off (progress, direction).

  Use them **judiciously**, each with a clear purpose, and in keeping with
  the app's tone.
- **Custom symbols:** start from a similar template and match its detail,
  weight, alignment and perspective. Aim for simple, recognisable, inclusive
  and directly related. Use negative side margins for badges. Annotate
  layers for animation, and draw whole shapes with erase layers. Use the
  component library for enclosures and badges. Give accessibility labels.
  Don't copy Apple products.

## App icons

- **Layered:** a background plus foreground layers, which the system renders
  with Liquid Glass (highlights, refraction, translucency). Build them in
  Icon Composer. A flat bitmap is segmented automatically, but less well.
- **Foreground layers:** crisp edges, not feathered. Vary opacity for depth.
  The background is a solid colour or gradient that sets off the foreground.
  Prefer vectors, with text outlined.
- **Shape:** provide **square, unmasked** layers. The system applies the
  rounded rectangle (iOS, iPadOS, macOS), circle (visionOS, watchOS) or
  rounded rectangle (tvOS). Keep the main content centred.
- **Design:**
  - simple, with one core idea in a minimal number of shapes;
  - consistent across platforms;
  - overlapping filled shapes for depth;
  - no text unless essential (no "Play", "New" and so on);
  - illustration rather than photo;
  - no thin hairlines or sharp corners;
  - no copies of UI components or screenshots;
  - no Apple hardware.
- **No baked-in effects:** the system adds highlights, shadows, bevels and blur.
- **Appearances:** default, dark, clear light and dark, tinted light and
  dark. Keep the same core features in all of them, base the dark one on the
  light, and avoid overly bright dark icons.
- **Specs:** iOS, iPadOS and macOS 1024×1024 px (square → rounded
  rectangle); tvOS 800×480 px with 2–5 parallax layers and a safe zone;
  visionOS 1024 px with 3 layers, circular; watchOS 1088 px, circular, no
  black background. Colour spaces: sRGB, Gray Gamma 2.2, Display P3.

## Images

- **Points vs pixels:** macOS and tvOS need **@1x and @2x**; iOS @2x and
  @3x; iPadOS and watchOS @2x; visionOS @2x or more (prefer vectors).
- Design at the lowest resolution and scale up. Put vector control points on
  whole values so they stay pixel-aligned at every scale.
- **Formats:**

  | Use | Format |
  |---|---|
  | Bitmaps | de-interlaced PNG |
  | PNGs that don't need 24-bit colour | 8-bit palette |
  | Photos | JPEG or HEIC |
  | Flat icons and art that must scale | PDF or SVG |

- **Embed a colour profile, and test on real devices.**
- **tvOS:** layered parallax images, with an opaque background layer, text
  in the foreground and a safe zone.
