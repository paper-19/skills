# The menu bar

From HIG → Components → The menu bar, read 2026-12-04, paraphrased.

The menu bar across the top of a Mac (or iPad) screen holds an app's
top-level menus. Mac users lean on it to learn what an app can do and to find
commands, so a consistent menu bar is essential to feeling at home on macOS.
General menu rules (labels, grouping, submenus) are in the Menus reference.

The **Shortcut** columns below are the standard macOS shortcuts for these
items, added for convenience: they aren't on this page, and were checked
against HIG → Inputs → Keyboards (see `../keyboards.md`). "—" means no
standard shortcut.

## Anatomy

When present, menus appear in this order:

1. **AppName** (a short form of the app's name, shown in bold)
2. **File**
3. **Edit**
4. **Format**
5. **View**
6. **App-specific menus,** if any
7. **Window**
8. **Help**

On macOS the Apple menu sits before them on the leading side, and menu bar
extras sit at the trailing end.

## Best practices

- **Keep the standard menus and their order.** The system implements many
  standard items for you; Edit → Copy lights up automatically for text in a
  standard field.
- **Always show the same items.** Disable an item that can't act right now;
  never hide it. A stable menu teaches people what the app supports.
- **Use the system's icons** for common actions (Copy, Share, Delete).
- **Support the standard shortcuts** for every standard item you include;
  invent custom shortcuts only when needed.
- **Prefer one-word menu titles;** they're compact and scannable. Use title
  case if more words are unavoidable.

## App menu

Items that apply to the whole app, not a task, document or window. About
comes first, alone in its own group (separator after it).

| Item | Action | Guidance | Shortcut |
|---|---|---|---|
| About AppName | Opens the About window with version and copyright | Short name, 16 characters or fewer; no version number in the label | — |
| Settings… | Opens the settings window | App-level settings only; document settings go in the File menu | ⌘, |
| App-specific items (optional) | Custom app-wide configuration | After Settings, in the same group | — |
| Services | Submenu of system and third-party services for the current context | macOS only | — |
| Hide AppName | Hides the app's windows and activates the last-used app | Same short name as About | ⌘H |
| Hide Others | Hides all other apps | macOS only | ⌥⌘H |
| Show All | Shows all other apps behind yours | macOS only | — |
| Quit AppName | Quits; with Option becomes Quit and Keep Windows | Same short name as About | ⌘Q (⌥⌘Q) |

## File menu

Commands for managing the app's files or documents. Rename it or remove it
if the app handles no files.

| Item | Action | Guidance | Shortcut |
|---|---|---|---|
| New *Item* | Creates a document, file or window | Name the item type (Calendar: New Event, New Calendar) | ⌘N |
| Open… | Opens the selection, or a chooser | Ellipsis when a chooser follows | ⌘O |
| Open Recent | Submenu of recent documents, usually with Clear Menu | Recognisable names, no paths; most recent first | — |
| Close | Closes the window or document; Option gives Close All. In tabbed windows, Close Tab replaces it | Consider also a Close Window item for tabbed windows | ⌘W (⌥⌘W; Close Window ⇧⌘W) |
| Close Tab | Closes the current tab; Option gives Close Other Tabs | — | ⌘W |
| Close File | Closes a file and all its windows | When the app opens several views of one file | — |
| Save | Saves the document | Autosave periodically; ask name and location for new documents; offer formats in a pop-up menu in the Save sheet | ⌘S |
| Save All | Saves every open document | — | — |
| Duplicate | Copies the document, both stay open; Option gives Save As | Prefer over Save As, Export, Copy To, Save To, which blur the relationship between files | ⇧⌘S (⌥⇧⌘S) |
| Rename… | Renames the document | — | — |
| Move To… | Chooses a new location | — | — |
| Export As… | Asks name, location and format; the original stays open, the export doesn't open | Only for formats the app doesn't normally handle | — |
| Revert To | With autosave, submenu of recent versions plus the version browser | The chosen version replaces the current one | — |
| Page Setup… | Panel for paper size, orientation; can be saved per document | Only for per-document print settings; global or frequently changed ones (printer, copies) belong in Print | ⇧⌘P |
| Print… | Standard Print panel (print, fax, save as PDF) | — | ⌘P |

## Edit menu

Changes to content in the current document or text container, plus the
Clipboard. Useful even in apps that aren't document-based. If the app
searches for files or objects rather than text, Find items may belong in the
File menu instead.

| Item | Action | Guidance | Shortcut |
|---|---|---|---|
| Undo | Reverses the last operation | Name the target: Undo Paste and Match Style, Undo Typing | ⌘Z |
| Redo | Reverses the last Undo | Name the target likewise | ⇧⌘Z |
| Cut | Removes selection to the Clipboard | — | ⌘X |
| Copy | Copies selection to the Clipboard | — | ⌘C |
| Paste | Inserts the Clipboard; it stays unchanged for repeat pastes | — | ⌘V |
| Paste and Match Style | Pastes, matching surrounding text style | — | ⌥⇧⌘V |
| Delete | Removes selection without using the Clipboard | Call it Delete, not Erase or Clear; it equals the Delete key | ⌫ |
| Select All | Selects all content in the container | — | ⌘A |
| Find | Submenu: Find, Find and Replace, Find Next, Find Previous, Use Selection for Find, Jump to Selection | — | ⌘F, ⌥⌘F, ⌘G, ⇧⌘G, ⌘E, ⌘J |
| Spelling and Grammar | Submenu: Show Spelling and Grammar, Check Document Now, Check Spelling While Typing, Check Grammar With Spelling, Correct Spelling Automatically | — | ⌘: and ⌘; for the first two |
| Substitutions | Submenu toggling Show Substitutions, Smart Copy/Paste, Smart Quotes, Smart Dashes, Smart Links, Data Detectors, Text Replacement | — | — |
| Transformations | Submenu: Make Uppercase, Make Lowercase, Capitalize | — | — |
| Speech | Submenu: Start Speaking, Stop Speaking | — | — |
| Start Dictation | Dictates text at the insertion point | Added by the system at the bottom | Fn twice (system) |
| Emoji & Symbols | Opens the Character Viewer | Added by the system at the bottom | ⌃⌘Space |

## Format menu

Text formatting. Omit it if the app has no formatted-text editing.

| Item | Submenu items | Shortcuts |
|---|---|---|
| Font | Show Fonts, Bold, Italic, Underline, Bigger, Smaller, Show Colors, Copy Style, Paste Style | ⌘T, ⌘B, ⌘I, ⌘U, ⌘+, ⌘−, ⇧⌘C, ⌥⌘C, ⌥⌘V |
| Text | Align Left, Align Center, Justify, Align Right, Writing Direction, Show Ruler, Copy Ruler, Paste Ruler | ⌘{, ⌘\|, —, ⌘}, —, —, ⌃⌘C, ⌃⌘V |

## View menu

Customises how all of the app's windows look. It never navigates or manages
specific windows; that's the Window menu.

- **Provide a View menu even with few view features;** an app with only full
  screen still gets a View menu holding Enter/Exit Full Screen.
- **Show/hide titles must reflect current state:** Show Toolbar when hidden,
  Hide Toolbar when visible.

| Item | Action | Shortcut |
|---|---|---|
| Show/Hide Tab Bar | Toggles the tab bar in tabbed windows | ⇧⌘T |
| Show All Tabs / Exit Tab Overview | Overview of all tabs | ⇧⌘\ |
| Show/Hide Toolbar | Toggles the toolbar | ⌥⌘T |
| Customize Toolbar… | Opens toolbar customisation | — |
| Show/Hide Sidebar | Toggles the sidebar | ⌃⌘S |
| Enter/Exit Full Screen | Full-screen window in a new space | ⌃⌘F (or Fn-F) |

## App-specific menus

Custom menus go between View and Window (Safari: History, Bookmarks).

- **Every custom command belongs in the menu bar,** even if it's also
  elsewhere and even if it's rare or advanced. That's where people look,
  it enables shortcuts, and it serves Full Keyboard Access users.
- **Mirror the app's hierarchy:** Mail orders Mailbox, Message, Format,
  because mailboxes contain messages, which contain formatting.
- **Order from most general or common to least.**

## Window menu

Navigates, arranges and manages windows. It doesn't customise windows (View)
or close them (File → Close).

- **Always provide it, even for a single-window app,** with Minimize and Zoom
  so Full Keyboard Access users can reach them.
- **Consider items to show and hide panels;** the font and colour panels are
  already in Format.

| Item | Action | Guidance | Shortcut |
|---|---|---|---|
| Minimize | Minimises to the Dock; Option gives Minimize All | — | ⌘M (⌥⌘M) |
| Zoom | Toggles between a content-fitted size and the user's size; Option gives Zoom All | Never use Zoom for full screen | — |
| Show Previous Tab | Previous tab | — | ⌃⇧Tab |
| Show Next Tab | Next tab | — | ⌃Tab |
| Move Tab to New Window | Detaches the tab | — | — |
| Merge All Windows | Combines windows into one tabbed window | — | — |
| Enter/Exit Full Screen | Full screen in a new space | Only here if there's no View menu, and keep Minimize and Zoom | ⌃⌘F |
| Bring All to Front | Brings all app windows forward, keeping position and order; Option gives Arrange in Front (tiled) | Same as clicking the Dock icon | — |
| *Open window names* | Brings that window forward | Alphabetical; no panels or modal views | — |

## Help menu

At the trailing end. With the Help Book format, macOS adds a search field at
the top automatically.

| Item | Action | Guidance | Shortcut |
|---|---|---|---|
| Send AppName Feedback to Apple | Opens Feedback Assistant | — | — |
| AppName Help | Opens Help Book content in Help Viewer | — | ⌘? |
| Additional items | Release notes, registration and so on | Separator before them; keep the total small, or link from the help instead | — |

## Dynamic menu items

An item that changes when a modifier (Control, Option, Shift or Command) is
held while the menu is open, such as Minimize → Minimize All with Option.

- **Never the only way to do something;** they're hidden, so use them for
  shortcuts to things achievable otherwise.
- **Mainly in menu bar menus,** not contextual or Dock menus where they'd be
  even harder to find.
- **One modifier only;** several keys at once is awkward and less
  discoverable (`isAlternate`).
- macOS sizes the menu to fit its widest item, dynamic ones included.

## macOS

- **The Apple menu** always comes first and can't be changed.
- **When space is short,** the system favours menus and essential extras,
  tightening spacing between titles and truncating if needed.
- **In full screen,** the menu bar hides until the pointer reaches the top.

### Menu bar extras

An icon in the trailing side of the menu bar that exposes app features while
the app runs, even when it isn't frontmost (`MenuBarExtra`). The system may
hide extras to make room for app menus or when there are too many.

- **Use a symbol** (SF Symbol, as is or customised, or a custom icon) drawn
  in black and clear so the system can tint it for light and dark menu bars
  and the selected state. **The menu bar is 24 pt tall.**
- **Open a menu, not a popover,** unless the feature is too complex for a
  menu.
- **Let people choose whether to show it,** normally via a setting; offering
  it during setup helps discovery.
- **Don't depend on it being visible;** the system hides and shows extras
  and you can't predict their position.
- **Offer the same features elsewhere too,** such as a Dock menu, which is
  always available while the app runs.

## Other platforms, briefly

- **iPadOS** has a similar menu bar, hidden until revealed, centred, with no
  Apple menu, no extras and a reduced app menu. Settings there opens the
  app's page in system Settings. Everything must also be reachable in the UI.
- Not supported in iOS, tvOS, visionOS or watchOS.

## Applying it to a desktop data app (suggestions, not the HIG)

- **App-specific menus** (named for the app's domain, such as Data, Device
  or Run) go between View and Window, ordered general to specific, and list
  every command including those reachable from toolbar, docks or ⌘K.
- **View holds Show/Hide Sidebar, panel toggles and full screen;** Window
  holds Minimize, Zoom and the list of open windows.
