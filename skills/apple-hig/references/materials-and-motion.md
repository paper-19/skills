# Materials and Motion

From HIG → Foundations → Materials (September 2025) and Motion (September 2025), paraphrased.

## Materials

Materials separate foreground (text, controls) from background (content,
solid colours) and let some colour through, which keeps a sense of place.
There are two kinds.

### Liquid Glass (2025+)

- A **functional layer** for controls and navigation (toolbars, tab bars,
  sidebars) floating above the content layer. Content can scroll and peek
  through beneath it.
- **Not in the content layer.** Content uses standard materials. The
  exception is transient interactive parts, such as a slider thumb or toggle,
  which take a glass look while being used.
- **Use it sparingly** on custom controls, only for the most important
  functional elements. Standard components adopt it automatically.
- **Variants:**
  - **Regular** (default): blurs and adjusts luminosity for legibility. Use it
    for text-heavy components (alerts, sidebars, popovers) or busy backgrounds.
  - **Clear:** very translucent, only over visually rich media. Add a dark
    dimming layer of about 35 % if the content behind is bright.
- The look responds to system settings: preferred glass look, Reduce
  Transparency and Increase Contrast.

### Standard materials

- Choose by **meaning and recommended use**, not by the colour a material
  seems to give, since system settings change it.
- Use **vibrant colours** on materials for legibility.
- Thicker materials are more opaque, with better contrast for fine text.
  Thinner ones are more translucent, and keep more context visible.
- **iOS:** ultra-thin, thin, regular and thick. Vibrancy levels for labels
  (label, secondary, tertiary, quaternary), fills (three levels) and
  separators. Avoid quaternary labels on thin and ultra-thin.
- **macOS:** several purpose-named materials (`NSVisualEffectView.Material`)
  and vibrant versions of all system colours. Decide where vibrancy helps
  custom views, and test it. Blending is *behind window* or *within window*.
- **tvOS:** ultraThin for full-screen views needing a light scheme, thin for
  light overlays, regular for overlays, thick for dark overlays.
- **visionOS:** windows use system glass, which adapts to its surroundings
  (there's no Dark Mode). Prefer translucency to opacity.
  - Materials: thin for interactive or selected elements, regular to
    separate sections, thick for a dark element on top of regular.
  - Vibrancy: label, secondary label, and tertiary for inactive items only.
- **watchOS:** materials in full-screen modals give context. Don't remove
  the defaults.

**For a custom-drawn app** (no system materials): use a solid
role-based surface for panels and chrome. If you add translucency, also
provide an opaque look for Reduce Transparency. Keep the controls layer
visually distinct from the content layer.

## Motion

- **Purposeful only:** motion supports the experience and never
  overshadows it. Gratuitous animation distracts and can cause discomfort.
- **Make motion optional:** never the only carrier of information. Pair it
  with haptics, audio or a state change, and honour Reduce Motion (see
  Accessibility).

### Feedback

- **Realistic and consistent with the gesture:** a view revealed by sliding
  down is dismissed by sliding up, not sideways.
- **Brief and precise:** short, precise feedback feels light and
  communicates better than prominent animation.
- **No added motion on frequent interactions:** standard elements already
  have subtle motion. Don't make people watch an animation every time.
- **Interruptible:** never make people wait for an animation to finish
  before acting, especially one they see repeatedly.
- Animated symbols (SF Symbols 5+) suit status and feedback. See the icons reference.

### Platform capabilities

- **Games:** hold a steady 30–60 fps by default, and offer power and
  performance options.
- **visionOS:**
  - avoid motion at the edges of vision;
  - make large moving objects translucent or lower their contrast;
  - fade out, move, then fade in to relocate something;
  - never rotate the world;
  - give a stationary frame of reference;
  - avoid sustained oscillation, especially around 0.2 Hz.
- **watchOS:** layout animations have built-in easing that can't be changed.

### For data displays

Live data (a streaming chart or plot) moving is content, not decoration, and
is exempt. The chrome around it shouldn't add motion. Panel and dock
transitions should be quick, or instant when Reduce Motion is on.
