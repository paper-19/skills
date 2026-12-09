# Offering help

From HIG → Patterns → Offering help, read 2026-12-04, paraphrased.

The best experiences are approachable enough to need little help, but
contextual help is worth offering where it's needed.

## Best practices

- **Let the task decide the kind of help.** A one- or two-step task suits a
  short inline description; complex or multistep goals may need a tutorial.
  Tie help to what people are doing right now, and make it easy to dismiss
  or skip.
- **Use relevant, consistent language and images.** Match the current
  context and input device, and the platform's vocabulary: on a Mac people
  **click**, not tap.
- **Make help content inclusive** (see Writing and inclusion).
- **Don't explain standard components or patterns.** Describe what a
  standard element does in your app instead. For a unique control or an
  unusual way of using an input device, orient people quickly, preferring
  animation or graphics to long text.

## Creating tips

A tip is a small, transient view that briefly explains a feature: new or less
obvious features, or a faster way to do something (TipKit).

- **Pick the right tip type.**
  - **Popover tip:** keeps the content flow intact.
  - **Inline tip:** keeps surrounding information visible. Use an
    **annotation** style when pointing at a specific element, a **hint**
    style when it isn't tied to one.
- **Tips are for simple features.** Easy to describe and done in a few
  steps; **more than three actions** is probably too complex for a tip.
- **Short, actionable, engaging.** One or two sentences of direct,
  action-oriented language saying what the feature does and how to use it.
  Nothing promotional, and nothing about other features or flows.
- **Target the right people.** Don't show a tip for a feature someone
  already uses. Use parameter- or event-based eligibility rules, and with
  several tips, limit frequency (for example **once every 24 hours**).
- **Include a recognisable image or symbol,** preferably the filled variant
  (a star for favourites, say). But if the tip points straight at the image
  in the UI, don't repeat it in the tip.
- **Add buttons to lead somewhere useful:** to the relevant settings, or to
  further resources such as a setup flow.

## macOS (and visionOS)

A **tooltip** (a "help tag" in user documentation) is a small, transient
view describing a control. On the Mac it appears when the pointer rests on
an element (`help(_:)`); in visionOS also when people look at it.

- **Describe only the control the pointer is on,** not its neighbours or a
  larger task.
- **Explain the action it starts,** usually beginning with a verb:
  "Restore default settings", "Add or remove a language from the list".
- **Don't repeat the control's name;** it wastes space and adds little.
- **Be brief: 60 to 75 characters at most,** remembering that localisation
  changes length. Sentence fragments without articles help. Needing much
  more text suggests the interface should be simpler.
- **Sentence case.** For full sentences, drop the final full stop unless
  your app's style requires it.
- **Consider state-specific tooltips,** with different text for a control's
  different states.

## Other platforms, briefly

No extra considerations for iOS, iPadOS, tvOS or watchOS. (Don't show
game-controller imagery to someone using a Siri Remote, for example.)

## Applying it to a desktop data app (suggestions, not the HIG)

- **Every icon-only toolbar or panel button gets a tooltip** in verb-first
  sentence case under 75 characters: "Export the selection as CSV",
  "Lock the axis to whole numbers".
- **State-aware tooltips** suit toggles such as live updates, auto-scroll
  and mute.
- **Tips** can introduce non-obvious gestures on the main view (such as
  scrolling or dragging to zoom), shown only to people who haven't used
  them and no more than about once a day.
- **No tooltip explains what a slider or menu is;** describe what it changes.
