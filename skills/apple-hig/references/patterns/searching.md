# Searching

From HIG → Patterns → Searching, read 2026-12-04, paraphrased.

People search across the device, within an app, and within a document. Inside
an app they expect a **search field**. Personalise where it helps: recent
searches, suggestions, completions or corrections based on earlier searches
in the app.

Some searches benefit from **scoping or filtering**, for example by creation
date, file size or file type (see Components → Scope bars and Tokens). For
content inside an open document, implement find-in-window or find-in-page
(macOS, iOS, iPadOS).

On macOS (and iOS, iPadOS), **Spotlight** searches all apps and the web. If
you index your content and describe it, people can find it without opening
your app first.

## Best practices

- **If search matters, give it a primary position.** Notes puts it in the
  bottom toolbar beside other key actions; tab-bar apps such as Photos give
  it its own tab.
- **Offer one place to search everything.** People like a single, clearly
  identified place to find anything. Apps with very distinct sections may
  add a local search that filters the current view (as Music does for songs
  and albums).
- **Always show the current scope.** Use descriptive placeholder text, a
  scope bar or a title, as Mail always names the mailbox being searched.
- **Offer suggestions.** Show recent searches before typing and predictive
  suggestions during typing, so people type less and find faster.
- **Mind privacy with search history.** Others may see the screen. If you
  show history, let people clear it.

## Systemwide search

- **Make content searchable in Spotlight.** Index it and give it descriptive
  metadata; Spotlight extracts, stores and organises this for fast search.
- **Define metadata for custom file types** with a Spotlight File Importer
  plug-in describing the metadata your format contains (`CSImportExtension`).
- **Use Spotlight for advanced file search inside your app,** such as a
  button that starts a Spotlight search from the current selection and shows
  the results, or a filtered subset, in a custom view.
- **Prefer the system open and save panels;** they include a search field
  that searches and filters the whole system (see File management).
- **Provide a Quick Look generator for custom file types,** so Spotlight and
  other apps can preview your documents.

## Platform considerations

No extra considerations for any platform, macOS included.

## Applying it to a desktop data app (suggestions, not the HIG)

- **One search entry point** (for example ⌘F or a ⌘K palette) that finds
  items, bookmarks, files and commands, with the scope named in the
  placeholder ("Search bookmarks").
- **Filter tokens** for type, tag, date or size suit a library.
- **Recent searches** are fine; offer a Clear Recent Searches item.
- **Custom file formats** benefit from Spotlight metadata and a Quick Look
  preview, if the app ships as a proper bundle.
