# Windows

From HIG → Components → Windows, read 2026-12-04, paraphrased.

A window presents an app's views and components. On macOS (and iPadOS and
visionOS) windows mark the edges of app content, separate it from the rest of
the system and enable multitasking within and between apps. They come with
system frames and controls for opening, closing, resizing and moving.

Two conceptual kinds:
- **Primary window:** the app's main navigation, content and related actions.
- **Auxiliary window:** one specific task or area. It doesn't navigate to
  other areas and usually has a button to close it once the task is done.

Layout inside a window is covered by the Layout reference.

## Best practices

- **Adapt fluidly to any size** to support multitasking and multiple windows.
- **Open new windows at the right moments.** Separate windows help
  multitasking and preserve context (Mail opens a window for Compose so the
  draft and the original message are both visible). Opening them by default
  without good reason creates clutter and confuses navigation.
- **Offer "open in new window" as an option,** for example from a context menu
  or the File menu (`OpenWindowAction`).
- **Don't build custom window chrome.** Avoid custom frames and controls and
  don't imitate the system's; anything less than a perfect match makes the
  app feel broken.
- **Call them "windows" in the interface,** whatever their type. Don't expose
  terms like "scene", which is an implementation word.

## macOS

Mac users run several apps at once, often with windows from many apps on one
desktop, and constantly move, resize, minimise and reveal them.

### Anatomy

- A window has a **frame** and a **body**. Dragging the frame moves the
  window; dragging edges usually resizes it.
- The frame sits above the body and can hold the **window controls** and a
  **toolbar**. Rarely, a **bottom bar** (part of the frame below the content)
  is added.

### States

| State | Meaning | Appearance |
|---|---|---|
| Main | The app's frontmost window; one per app | Grey close/minimise/zoom buttons unless also key |
| Key | The active window that receives input; one on screen at a time. Usually the main window, but a floating panel can be key instead | Coloured close, minimise and zoom buttons |
| Inactive | Any window not in the foreground | Grey controls, no vibrancy, so it looks subdued and farther away |

- People make a window key by clicking it. Clicking the Dock icon brings all
  the app's windows forward, but only the most recently used becomes key.
- Some panels, such as Colors and Fonts, become key only when people click
  their title bar or a control that needs typing, like a text field.

### Rules

- **Custom windows must show the system state appearances.** People rely on
  the differences to know which window is in front and which takes input.
  System components update background and buttons automatically; custom
  implementations must do this themselves.
- **Keep critical information and actions out of a bottom bar;** people often
  move windows so the bottom edge is off screen. If you have one, show only a
  little information about the window's content or selection, as the Finder's
  status bar does (item count, selection count, free disk space). For more,
  use an inspector, typically on the trailing side of a split view.

## Other platforms, briefly

- **iPadOS:** full-screen or windowed mode, chosen by the user; in windowed
  mode, keep leading toolbar buttons clear of the window controls; consider a
  pinch gesture to open content in a new window.
- **visionOS:** default windows (glass, 1280×720 pt by default, placed about
  2 m away, appearing about 3 m wide) and volumes for 3D content. Keep the
  glass background, size windows to minimise empty space, shape them to their
  content, and set minimum and maximum sizes so layouts never break.
- Not supported in iOS, tvOS or watchOS.

## Applying it to a desktop data app (suggestions, not the HIG)

- **One primary window** with sidebar, main view and inspector; auxiliary
  windows only for self-contained tasks or when people ask ("Open in New
  Window" for a second view or a document).
- **Apps drawn by a custom UI framework** (GPUI, Electron, a game engine)
  rather than AppKit or SwiftUI **should still keep the frame native:**
  standard traffic-light controls, title bar and toolbar, with key versus
  inactive appearance (dimmed accents, no vibrancy) handled explicitly if
  anything custom is drawn.
- **Status line at the bottom is for low-stakes readouts** (throughput,
  CPU, connection health), never the only place for start, stop or errors.
