# Sliders

From HIG → Components → Sliders, read 2026-12-04, paraphrased.

A slider is a horizontal track with a control called the **thumb**, which
people move between a minimum and maximum. The track between the minimum and
the thumb fills with colour. Optional icons at each end can illustrate what
the minimum and maximum mean.

## Best practices

- **Customise the look only when it adds value.** Track colour, thumb image
  and tint, and end icons can match the app and express intent (an
  image-size slider with a small image icon on the left and a large one on
  the right).
- **Keep directions familiar.** Horizontal: minimum on the leading side,
  maximum on the trailing side (0 % to 100 %). Vertical: minimum at the
  bottom, maximum at the top.
- **Pair with a text field and stepper,** especially for wide ranges, so
  people can see the exact value, type one, and step in whole units.

## macOS

- **Sliders can have tick marks** to help pinpoint values.
- **Linear slider:** a narrow lozenge thumb; the track fills from the
  minimum to the thumb; often has end icons.
- **Circular slider:** a small circle thumb; tick marks appear as evenly
  spaced dots around the circumference.
- **Give live feedback as the value changes,** showing results in real time
  (Dock icons resize as the Dock Size slider moves).
- **Choose the style people expect:**

  | Style | Use when | Example |
  |---|---|---|
  | Horizontal (linear) | Fixed start and end | Opacity 0–100 % |
  | Circular | Values repeat or continue indefinitely | Rotation 0–360°; spin count (4 spins = 1440°) |

- **Introduce a slider with a label:** sentence-style capitalisation, ending
  with a colon.
- **Use tick marks for clarity and accuracy;** they show the scale and help
  people find specific values.
- **Label tick marks for extra clarity,** with numbers or words. Labelling
  every tick is rarely needed; often the minimum and maximum suffice. For
  non-linear scales (as in the former Energy Saver pane), periodic labels
  give context.
- **Show a tooltip with the thumb's value** when the pointer rests over it.

## Other platforms, briefly

- **iOS, iPadOS:** don't use a plain slider for audio volume; use the system
  volume view.
- **visionOS:** prefer horizontal sliders (side-to-side gestures are easier).
- **watchOS:** discrete or continuous track with side buttons that step by a
  set amount; plus and minus glyphs by default.
- Not supported in tvOS.
