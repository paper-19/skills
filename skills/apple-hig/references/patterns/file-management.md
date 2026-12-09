# File management

From HIG → Patterns → File management, read 2026-12-04, paraphrased.

Document-based apps (Pages, Keynote, Photos, Preview) let people create,
edit and save files, often with their own ways to browse for content. People
also manage files outside any app: on the Mac through the Finder (on iPhone,
iPad and Vision Pro through Files). tvOS and watchOS have no document
browsing.

## Creating and opening files

- **Use menus and keyboard shortcuts for New and Open.** On macOS these live
  in the **File menu** (⌘N, ⌘O); on iPadOS they also appear in the
  hold-⌘ shortcuts overlay. Also offer an **Add (+)** button for new
  documents; on the Mac its action belongs in the File menu too.
- **A custom file browser must respect the platform's file system.** People
  know the Finder's layout. Open on the most relevant place (Documents,
  iCloud, the last-used location), but let people reach the rest.

## Saving work

- **Work is preserved unless people cancel or delete it.** Avoid requiring
  an explicit save: save periodically while editing, and when a file is
  closed or people switch apps.
- **Hide file extensions by default, but let people show them,** and reflect
  that choice in every open and save panel.

## Quick Look previews

Quick Look shows previews of files inside your app, sometimes interactive:
playing an audio file, marking up a photo, rotating or scaling a 3D model.

- **Use a Quick Look viewer for files your app can't open,** such as
  attachments, so people can preview them without leaving.
- **Provide a Quick Look generator for custom file types,** so the Finder,
  Spotlight and other apps can preview your documents and people find them
  more easily.

## macOS

### Custom file management

- **Use the standard file browser** unless there's an important reason not
  to; people strongly associate the Finder-style experience with files.
- **Make a custom open interface convenient:** offer Open Recent alongside
  Open, filtering criteria, and multiple selection. The open panel's Open
  button can be renamed for the task (for example **Insert** when the file's
  contents go into the current document).
- **Provide a save interface** for changing name, format and location. New
  documents are "Untitled" until named. Default to a sensible location, and
  if you support several formats, let people pick one.
- **Consider a Save dialog accessory view** with relevant options (Mail's
  option to include attachments, for example).

### Finder Sync extensions

If the app syncs local and remote files, a Finder Sync extension can show
sync status and controls in the Finder:

- badges for each item's sync status;
- contextual menu items for file and folder tasks (favouriting,
  password-protection);
- toolbar buttons for global actions such as starting a sync.

### When autosave is off

People can turn autosave off with "Ask to keep changes when closing
documents" in Desktop & Dock settings.

- **Prevent lost work:** show that a document has unsaved changes, and
  present a save dialog when people close it, quit, log out or restart.
- **Mark unsaved changes only when autosave is off:** a dot in the window's
  close button and beside the document name in the Window menu. With
  autosave on, the dot misleads people into thinking they must act.
- **"Edited" in the title bar** is allowed either way, but remove it as soon
  as an autosave or explicit save happens.

## Other platforms, briefly

- **iOS, iPadOS document launcher** (iOS 18 and later): a full-screen browser
  with a title card (app name plus primary and secondary buttons, such as
  Start Writing and Choose a Template), a background with optional
  accessory images, and a file-browser sheet. Keep the background simple and
  distinct, keep the name and buttons visible past accessories, and animate
  gently if at all.
- **File provider extensions** (iOS, iPadOS): show only files relevant to
  the context, with dates, sizes and local/remote status; let people pick an
  export destination and create folders; don't add a second top toolbar.
- **tvOS, visionOS, watchOS:** no extra considerations.

## Applying it to a desktop data app (suggestions, not the HIG)

- **Documents and data files open via File → Open (⌘O) and Open Recent,**
  using the standard panel; export uses the save panel with a format
  choice (CSV, JSON and so on) and an accessory view for options.
- **Bookmarks, layouts and settings save automatically;** never ask "Save
  changes?" for app state.
- **Name new files automatically** (timestamp, source) rather than
  "Untitled".
