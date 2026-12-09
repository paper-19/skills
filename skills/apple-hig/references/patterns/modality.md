# Modality

From HIG → Patterns → Modality, read 2026-12-04, paraphrased.

A modal presentation shows content in a separate, dedicated mode that blocks
interaction with the parent view and needs an explicit action to dismiss.
It can:

- make sure people see, and act on, critical information;
- offer options to confirm or modify the action just taken;
- support a distinct, narrowly scoped task without losing the previous
  context;
- give an immersive experience or help people concentrate on a complex task.

Every platform has alerts. Others include activity views, sheets,
confirmation dialogs and action sheets. For a distinct task, **macOS apps
tend to use sheets or popovers, or simply a separate window.** Full-screen
modal experiences suit temporary viewing (media) or multistep tasks
(editing); nonmodal full-screen use is covered in Going full screen.

## Best practices

- **Go modal only when there's a clear benefit.** It removes people from
  their context and demands a dismissal, so use it only to aid focus or for
  choices affecting their content or device.
- **Keep modal tasks simple, short and streamlined.** A complicated one
  makes people lose track of what they suspended, especially if it hides
  that context.
- **Don't build an app within the app.** A hierarchy of views inside a modal
  task makes people forget how to get back. If subviews are unavoidable,
  give a single path through them, and no buttons that could be mistaken for
  the dismiss button.
- **Consider a full-window modal for in-depth content or complex tasks**
  (video, photos, camera, marking up a document, editing a photo); it
  minimises distraction.
- **Always offer an obvious way out, following platform convention.** **On
  macOS (and tvOS) people expect the dismiss button in the main content
  view** (for example Cancel/Done at the bottom of a sheet). iOS, iPadOS and
  watchOS use a top-toolbar button or a swipe down.
- **Protect against data loss on dismiss.** Whether closed by gesture or
  button, if closing would lose user-created content, explain this and offer
  ways to resolve it, such as a save option.
- **Name the task.** A title, plus descriptive or guiding text if needed,
  helps people keep their place, since they may not return straight away.
- **One modal at a time.** Let people dismiss one before presenting another.
  Stacked modals clutter the screen, look disorganised and add cognitive
  load, especially when one covers another. An alert may sit above
  everything, including other modals, but **never show two alerts at once.**

## Platform considerations

No extra considerations for any platform, macOS included.

## Other platforms, briefly

- **visionOS:** in the Shared Space a full-screen modal fills a window; in a
  Full Space it can become more immersive.

## Applying it to a desktop data app (suggestions, not the HIG)

- **Use sheets for short, scoped tasks** (add a bookmark, export a
  file), with Cancel and the default action at the bottom of the sheet.
- **Keep live data updating behind a sheet;** prefer nonmodal panels or an
  inspector for anything people tweak while watching the result.
- **Settings is a separate window, not a modal.**
