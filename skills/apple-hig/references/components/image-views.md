# Image views

From HIG → Components → Image views, read 2026-12-04, paraphrased.

An image view shows one image, or occasionally an animated image sequence,
over a transparent or opaque background. The image can be stretched,
scaled, sized to fit or pinned to a position. Image views are normally not
interactive.

## Best practices

- **Use an image view only to display an image.** If an image must be
  clickable, put it in a system button rather than adding button behaviour to
  an image view.
- **For icons, prefer a symbol or interface icon.** SF Symbols are vector
  images that take colour and opacity. An interface icon (glyph, template
  image) is usually a bitmap whose opaque pixels can be tinted. Both can pick
  up the accent colour people choose.

## Content

- Image views accept rich formats such as PNG, JPEG and PDF.
- **Be careful putting text over images.** Overlays hurt both the image and
  the text's legibility. Ensure strong contrast and help the text stand out,
  for example with a text shadow or a background layer.
- **Keep every frame of an animated sequence the same size.** Prescale images
  to the view so the system needn't scale them; if it must, it performs better
  when all frames share size and shape.

## macOS

- **Editable image: use an image well.** It's an image view that supports
  copy, paste, drag and drop, and clearing with the Delete key.
- **Clickable image: use an image button.** It shows an image or icon in a
  view and triggers an immediate app-specific action.

## Other platforms, briefly

- **tvOS:** images often stack transparent layers for depth (layered images).
- **visionOS:** windows can show 2D, stereoscopic and spatial photos;
  RealityKit can place images beside 3D content.
- **watchOS:** animate with SwiftUI where possible.
