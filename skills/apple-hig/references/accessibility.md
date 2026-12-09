# Accessibility

From HIG → Foundations → Accessibility (last changed June 2025), paraphrased.

An accessible interface has three qualities:
- **Intuitive:** familiar, consistent interactions.
- **Perceivable:** information never depends on a single sense (sight, hearing, speech or touch).
- **Adaptable:** it supports the system's accessibility features and personal settings.

Audit with Accessibility Inspector.

## Vision

People may be blind, colour blind, have low vision or light sensitivity, or be
in bright sun or low light.

- **Support larger text:** ideally up to 200 % enlargement (140 % on watchOS),
  through Dynamic Type or your own setting. **macOS has no Dynamic Type**, so a
  Mac app that wants this needs its own text-size control.
- **Use the recommended sizes:**

  | Platform | Default size | Minimum size |
  |---|---|---|
  | iOS, iPadOS | 17 pt | 11 pt |
  | **macOS** | **13 pt** | **10 pt** |
  | tvOS | 29 pt | 23 pt |
  | visionOS | 17 pt | 12 pt |
  | watchOS | 16 pt | 12 pt |

  Thin weights need sizes above these.
- **Meet minimum contrast** (WCAG AA, as Accessibility Inspector checks; APCA is an alternative measure):

  | Text size | Weight | Minimum ratio |
  |---|---|---|
  | Up to 17 pt | any | 4.5:1 |
  | 18 pt and up | any | 3:1 |
  | any | bold | 3:1 |

  If the default look doesn't meet these, at least provide a higher-contrast
  scheme when Increase Contrast is on. Check both light and dark.
- **Prefer system-defined colours:** they have accessible variants for
  Increase Contrast and for light and dark.
- **Never use colour alone:** red–green and blue–orange pairs are the common
  failures. Add a shape, icon or text. Consider letting people customise
  colour schemes, such as chart colours.
- **Describe the UI for VoiceOver:** every element gets a label.

## Hearing

- **Text alternatives for audio and video:**
  - captions: text synchronised with the media;
  - subtitles: the dialogue in the viewer's language;
  - audio descriptions: narration of what's only shown visually;
  - transcripts: a full text version.
- **Pair audio cues with haptics or visuals:** a success chime or error sound
  needs a visible or tactile counterpart. Point at where the action is needed,
  not just make a sound.

## Mobility

- **Control sizes:**

  | Platform | Default | Minimum |
  |---|---|---|
  | iOS, iPadOS | 44×44 pt | 28×28 pt |
  | **macOS** | **28×28 pt** | **20×20 pt** |
  | tvOS | 66×66 pt | 56×56 pt |
  | visionOS | 60×60 pt | 28×28 pt |
  | watchOS | 44×44 pt | 28×28 pt |

- **Spacing matters as much as size:** about 12 pt of padding around bezelled
  elements, and about 24 pt around the visible edges of borderless ones.
- **Gestures:** use the simplest gesture for frequent actions, with no custom
  multi-finger gestures. Always give an on-screen alternative, such as a
  button next to a swipe.
- **Voice and assistive input:** support Voice Control (label everything),
  Siri and Shortcuts, Full Keyboard Access, Switch Control, AssistiveTouch and
  Pointer Control.

## Speech

- **The keyboard alone must work:** support Full Keyboard Access, and don't
  override system or accessibility shortcuts.
- **Support Switch Control.**

## Cognitive

- **Keep actions simple:** familiar system gestures and behaviours rather
  than ones people have to learn.
- **Avoid time-boxed UI:** don't auto-dismiss views on a timer; prefer an
  explicit dismiss action. If something does auto-dismiss, make sure its
  content can be reached another way (for example, a message history).
- **Let people control audio and video playback:** no autoplay without
  controls.
- **Respect Dim Flashing Lights.**
- **Be careful with fast or blinking animation.** Honour Reduce Motion:
  - reduce automatic and repeating animation (zooming, scaling, motion at the edges);
  - tighten springs, so there's less bounce;
  - track animations directly to gestures;
  - avoid animating depth changes along the z-axis;
  - replace x, y and z transitions with fades;
  - avoid animating into or out of blur.
- **Assistive Access** (iOS and iPadOS):
  - keep only the core functionality;
  - one interaction per screen;
  - confirm twice before anything hard to undo.

## visionOS

Prioritise comfort:
- keep the UI within the field of view, preferring horizontal layouts;
- slow down peripheral motion;
- be gentle with camera motion;
- don't anchor content to the head;
- avoid large, repeated gestures.
