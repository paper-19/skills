# Sidebars

From HIG → Components → Sidebars, read 2026-12-04, paraphrased.

A sidebar sits on the leading side of a view and navigates between areas of
the app or top-level collections such as folders and playlists. It needs a
lot of space in both directions; where space is short, a more compact
control such as a tab bar may suit better, and some tab bar styles offer
both.

## Best practices

- **Let rich content extend beneath the sidebar.** On macOS, iOS and iPadOS
  the sidebar floats above content in the Liquid Glass layer. Let content
  scroll horizontally under it, or use a background extension effect that
  mirrors adjacent content under it (`backgroundExtensionEffect()`).
- **Let people customise the contents** where possible: which areas appear
  and in what order.
- **Use disclosure controls to group a large hierarchy** and keep the
  sidebar's height manageable.
- **Use familiar symbols for items.** SF Symbols, or a custom symbol rather
  than a bitmap if you need your own icon.
- **Let people hide the sidebar** with the platform's usual means. On macOS:
  a show/hide button and Show Sidebar / Hide Sidebar in the View menu. **Don't
  hide it by default,** or it won't be discovered.
- **No more than two levels of hierarchy.** Deeper data calls for a split
  view with a content list between the sidebar and the detail view.
- **With two levels, title each group with a short descriptive label;** drop
  unnecessary words.
- **Icon colours must have a purpose.** By default sidebar icons use the
  accent colour. On macOS people can change the system accent colour and
  expect every sidebar icon to follow it. A fixed colour used sparingly can
  carry meaning (Mail's yellow VIP icon).

## macOS

- **Sidebar size is small, medium or large,** which sets row height, text
  size and glyph size. You can set it in code, but people can also change it
  via the sidebar icon size option in General settings, so design for all
  three.
- **Consider auto-collapsing the sidebar when the window shrinks,** as Mail
  does to give the message content more room, and revealing it again as the
  window grows.
- **Keep critical information and actions away from the bottom of the
  sidebar;** people often move windows so the bottom edge is off screen.

## Other platforms, briefly

- **iOS, iPadOS:** the `sidebarAdaptable` tab view switches between tab bar
  and sidebar and adapts to width. Consider a tab bar first; its sidebar form
  can reach less-used areas.
- **visionOS:** for deep hierarchies, a sidebar can live inside a tab;
  selections in it must not switch tabs.
- Not supported in watchOS.

## Applying it to a desktop data app (suggestions, not the HIG)

- **Sidebar for top-level collections:** sources, libraries, bookmarks,
  saved views. Two levels at most; deeper content goes in a list pane.
- **Toggle with ⌃⌘S and a toolbar button;** collapse automatically in narrow
  windows. No connect/start buttons pinned to its bottom edge.
- **Icons follow the accent colour** unless a fixed colour carries meaning,
  such as a red "live" or error indicator.
