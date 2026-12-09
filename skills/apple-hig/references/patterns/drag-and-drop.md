# Drag and drop

From HIG → Patterns → Drag and drop, read 2026-12-04, paraphrased.

People select content at a **source** and drop it at a **destination**,
within one container, between containers (two sides of a split view) or
between apps. **Defaults: within the same container a drop moves; to a
different container it copies; between apps it always copies.** On a Mac
people drag with a pointing device, Full Keyboard Access, VoiceOver or a
touch display; Universal Control also drags between Mac and iPad.

## Best practices

- **Support drag and drop everywhere you can.** People try it everywhere.
  System text fields and views support it already.
- **Offer alternatives,** such as menu commands to copy or move an item, for
  when dragging is awkward or impossible.
- **Decide move versus copy deliberately.** Keep the defaults unless people
  would expect otherwise; pick the behaviour least likely to frustrate or
  lose data.
- **Support multi-item drags** where sensible. **macOS also lets people
  gather items from several apps into one drag.**
- **Prefer undoable drops.** Where a drop can't be undone, ask for
  confirmation first (the Finder warns before dropping into a write-only
  folder) or offer another way to reverse it.
- **Offer several representations, highest fidelity first,** so the
  destination takes the best it can use: vector PDF, then lossless PNG with
  transparency, then lossy JPEG; or a native chart object, then an image
  of it.
- **Consider spring loading:** dragging content over a button or segmented
  control activates it (Calendar moves an event by hovering it over the
  Day/Week/Month/Year segments). On a Mac with a Magic Trackpad, a
  force-click while holding the content activates the control.

## Providing feedback

Give clear, continuous feedback throughout.

- **Show a drag image once the pointer has moved about 3 pt,** ideally a
  translucent version of the content so destinations stay visible beneath.
  Keep it until the drop.
- **Adapt the drag image if it clarifies the result** (a photo growing to
  its default size in the document). **Flocking** groups multiple items so
  people can check none are missing, then ungroups them on drop. Avoid
  constant, radical changes.
- **Show whether a destination accepts the content:** an insertion point or
  highlight only when it can, and nothing, or a "not allowed" sign such as
  SF Symbol `circle.slash`, when it can't. Show cues only while hovering over
  the destination, and identify one destination at a time.
- **Show failure:** on an invalid or failed drop, animate the item back to
  its source (if visible) or scale it up and fade it out.

## Accepting drops

- **Auto-scroll a long scrolling destination** while the item is over it;
  stop once the drag leaves it.
- **Take the richest version you can use** (the native chart object if you
  support charts, otherwise the image).
- **Extract only what's relevant:** a contact dropped into an email
  recipient field yields just name and address.
- **Check the Option key at drop time.** Holding ⌥ forces a copy within the
  same container; releasing it before the drop makes it a move.
- **Show progress for slow transfers:** a progress indicator, and in
  collections, lists and tables a placeholder at the drop location. The
  system may alert for slow transfers between apps.
- **Show that a dropped-on task has started** (printing, say) and keep
  reporting its progress.
- **Style dropped text sensibly:** keep its attributes if the destination
  supports them, otherwise adopt the destination's style.
- **Keep dropped content selected in the destination.** A same-container
  move removes the original; a same-container copy deselects the original;
  a drag to another container deselects the source.

## macOS

- **Consider dragging content into the Finder** as a file your app can
  reopen (Calendar exports an event as `.ics`). Otherwise use a
  **clipping**, a temporary container for dragged content (unrelated to the
  Clipboard) that people can later drag into a text field.
- **Allow dragging a background selection** (selected content in an
  inactive window, styled differently) into the active window without
  bringing the inactive one forward.
- **Allow dragging unselected items from an inactive window** without
  disturbing its existing background selection, as the Finder does.
- **Show a count badge on multi-item drags:** a small filled oval with the
  number of items. If a destination accepts only some, update the number.
- **Change the pointer to predict the result:** copy, drag link,
  disappearing item, operation not allowed (see Pointers).
- **Select and drag in one motion** for single items, with no pause between
  selecting and dragging.

## Other platforms, briefly

- **iPadOS:** people can add items to a drag in progress; support flocking
  and multiple simultaneous drops.
- **visionOS:** pinch and hold to drag in any direction, including depth.
  Content dropped into empty space can open a window in your app via an
  associated `NSUserActivity`.
- **tvOS, watchOS:** not supported.

## Applying it to a desktop data app (suggestions, not the HIG)

- **Files drag to and from the Finder as real files;** list items and
  bookmarks reorder by dragging (⌥ duplicates), with undo and matching
  Edit menu commands.
- **An item dropped on the main view acts on it** (opens, adds or jumps to
  it); highlight the view only while a valid item hovers.
