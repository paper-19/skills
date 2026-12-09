# Setup: packages, installing, self-hosted fonts, upgrades

Start to use: https://design-system.canada.ca/en/start-to-use/develop/ (French
https://design-system.canada.ca/fr/demarrer/developpement/).

## Contents
1. Packages and versions
2. Installing
3. Editor support
4. Serving the fonts yourself
5. Upgrading and migrating

## 1. Packages and versions

| Package | What | Latest (2026-10-31) |
| --- | --- | --- |
| `@gcds-core/components` | Stencil web components; `dist/gcds/gcds.css` (all tokens, a Google Fonts `@import`, the icon font from the GCDS CDN); `dist/gcds/gcds.esm.js` (registers every component, loading each on first use); `loader` (`defineCustomElements`, `setNonce`); `hydrate` (undocumented Stencil server rendering); `specs/` (Custom Elements Manifest, VS Code and JetBrains data) | 1.7.0 (2026-10-21) |
| `@gcds-core/components-react`, `-angular`, `-vue` | wrappers around the same components for those frameworks; the docs' install pages cover them | 1.7.0 |
| `@gcds-core/css-shortcuts` | optional reset and utility classes (`dist/gcds-css-shortcuts.min.css`; also `@import`s Google Fonts): `foundations.md` §8 | 1.2.0 |
| `@gcds-core/fonts` | Lato 700 (normal and italic), Noto Sans 300–700 (each normal and italic), Noto Sans Mono, as woff2 and woff; `gcds-icons` (woff, ttf, eot, svg: no woff2); sample CSS with placeholder paths | 1.1.1 |
| `@gcds-core/tokens` | the tokens as CSS, SCSS, JS, Tailwind and Figma files; only needed to use tokens outside `gcds.css` | 1.6.0 |
| `@gcds-core/create-app` | starter-project CLI (below) | 0.1.0 |

- **Deprecated** (moved in 2026): `@cdssnc/gcds-components` (and its `-react`, `-angular`, `-vue` wrappers) →
  `@gcds-core/components…`; `@cdssnc/gcds-components-react-ssr` → removed, no replacement; `@cdssnc/gcds-utility` →
  `@gcds-core/css-shortcuts`; `@cdssnc/gcds-tokens` → `@gcds-core/tokens`; `@cdssnc/gcds-fonts` → `@gcds-core/fonts`.
  The old packages print a deprecation notice and get no updates; `gcds-lookup.mjs version` flags them.
- 1.x promises no breaking changes in minor or patch releases. Still pin exact versions (an exact version in
  `package.json`, or a pinned CDN URL; `@latest` brings surprise changes) and read the changelog before upgrading:
  https://github.com/cds-snc/gcds-components/blob/main/CHANGELOG.md. Recent releases: 1.5.0 (2026-08-12: alert roles,
  signature sizing for FIP), 1.6.0 (2026-09-08: date input `autocomplete`, card read-aloud fix, dynamic alerts
  announced), 1.7.0 (2026-10-21: Custom Elements Manifest, error message icon, error summary list markers).
- When the docs and the installed package disagree, the package wins.
- Not in GCDS (October 2026): no supported server-side rendering, no dark mode.

## 2. Installing

**A new project**: the starter CLI asks for a directory and a starter template, then optionally installs and runs
`git init`. It downloads the template from `cds-snc/gcds-examples` (`starter-apps/`) on `main` at run time, so the
result is whatever that branch holds that day:
```sh
npm create @gcds-core/app@latest
```

**npm** (in the project root):
```sh
npm install @gcds-core/components
```
then in the `head` of every page:
```html
<link rel="stylesheet" href="/node_modules/@gcds-core/components/dist/gcds/gcds.css">
<script type="module" src="/node_modules/@gcds-core/components/dist/gcds/gcds.esm.js"></script>
```
(or the same two files copied or bundled into wherever the site serves its assets).

**CDN**, pinned (recommended):
```html
<link rel="stylesheet" href="https://cdn.design-system.canada.ca/@gcds-core/components@1.7.0/dist/gcds/gcds.css">
<script type="module" src="https://cdn.design-system.canada.ca/@gcds-core/components@1.7.0/dist/gcds/gcds.esm.js"></script>
```
CSS Shortcuts, optional, after it: `https://cdn.design-system.canada.ca/@gcds-core/css-shortcuts@1.2.0/dist/gcds-css-shortcuts.min.css`
(or `npm install @gcds-core/css-shortcuts`).

- A `type="module"` script needs the page served over HTTP, not opened from `file://`.
- **Registering from your own script** instead of `gcds.esm.js`:
  `import {defineCustomElements} from '@gcds-core/components/loader'; defineCustomElements();`. A bundler then
  splits each component into a chunk loaded the first time a page uses it.
- **Before registration** the elements are unknown light DOM; Stencil hides each until it's upgraded (it gets the
  `hydrated` class). Content that must be readable without JavaScript shouldn't depend on a component.
- **Content Security Policy**: pass a nonce with `setNonce()` from the loader or `<meta name="csp-nonce">`; allow
  the other origins in `foundations.md` and §4, or remove them.
- **Server-rendered pages**: render the custom elements with every attribute in the HTML (kebab-case names, JSON
  strings), so the browser upgrades a complete element. An element upgraded with its required attributes missing
  logs "Render error, please check required properties" and renders nothing, even if a script sets them later.
  Register after any client-side framework has taken over the page: some components change their own light DOM on
  upgrade (`gcds-card` adds text mirrors, `gcds-table` clones its cell templates).

## 3. Editor support

`@gcds-core/components/specs/` holds a Custom Elements Manifest (`custom-elements.json`, 1.7.0+), `web-types.json`
and `vscode-data.json`. JetBrains IDEs read them automatically. VS Code, for HTML, in `.vscode/settings.json`:
```json
{ "html.customData": ["./node_modules/@gcds-core/components/specs/vscode-data.json"] }
```

## 4. Serving the fonts yourself

By default the type comes from other origins: `gcds.css` and CSS Shortcuts each start with
`@import url("https://fonts.googleapis.com/css2?family=Lato…&family=Noto+Sans…&family=Noto+Sans+Mono…")`, and both
declare the `gcds-icons` `@font-face` from `https://cdn.design-system.canada.ca/@gcds-core/fonts@1.1.1/icons/…`
(woff and ttf). A later stylesheet can't cancel an `@import`. To serve everything yourself:
1. Install `@gcds-core/fonts` (pinned) and serve its `fonts/` files.
2. Write your own `@font-face` rules, loaded before `gcds.css`: Lato 700 normal and italic; Noto Sans 300, 400,
   500, 600, 700, each normal and italic; Noto Sans Mono; `gcds-icons` from woff and ttf with `font-display: block`
   (an icon never flashes as a letter); `font-display: swap` for the text faces. The package's sample CSS files
   (`fonts/*/gcds-*.css`) have `path/to/file` placeholders and also style `h1`–`h6`, `body` and `code`: copy the
   `@font-face` rules, not the rest. The package has Lato only at 700: anything asking for Lato 400 or 600 (the
   stepper asks for 600) gets 700.
3. Remove the remote references from the copy of `gcds.css` you serve (and CSS Shortcuts, if used): the
   `fonts.googleapis.com` `@import` and any `@font-face` whose `src` is an `http(s)` URL. In a build, a small PostCSS
   plugin can drop them; otherwise keep a vendored copy with those lines removed and redo it on each upgrade.
4. Check in the browser: no request leaves the site (network panel), and `document.fonts` shows the faces loaded.
5. `gcds-topic-menu` (fetches its menu from canada.ca) and the default `gcds-search` action (submits to canada.ca)
   also reach other origins (`components.md` §4).

## 5. Upgrading and migrating

Within 1.x:
1. Read the changelog entries between the versions.
2. Snapshot the API before and after: for each tag in `gcds-lookup.mjs components`, save `props <tag>`, plus
   `tokens` and `icons`; install the new version; diff. A renamed or removed attribute, slot, event, token or icon has
   to be fixed in pages and in this skill.
3. Re-check the font stripping (§4): how the stylesheets load fonts can change.
4. Run `gcds-lookup.mjs check` on the markup, then look at the pages (SKILL.md rule 12).

From the alpha `@cdssnc/*` packages to `@gcds-core/*` 1.x (from 0.39.0 or later):
- Rename the packages and paths (`@cdssnc/gcds-components/dist/gcds/gcds.css` →
  `@gcds-core/components/dist/gcds/gcds.css`; `@cdssnc/gcds-utility/dist/gcds-utility.min.css` →
  `@gcds-core/css-shortcuts/dist/gcds-css-shortcuts.min.css`).
- Removed attributes: card `card-title-tag="a"`; container `centered` (→ `alignment="center"`) and `main-container`
  (→ `layout="page"`, with `tag="main"` for the main container); footer `wordmark-variant`; grid `centered`
  (→ `alignment="center"`); header `signature-variant` (a white signature goes in the `signature` slot); link `variant`
  (→ `link-role`); notice `type` (→ `notice-role`); textarea `character-count` (→ `maxlength`, `hide-limit` hides the
  counter); top nav `alignment` `left`/`right` (→ `start`/`end`; `center` removed); input `placeholder` (removed in
  0.39). Components `gcds-phase-banner` and `gcds-verify-banner` removed.
- `gcds.css` now imports Google Fonts itself: remove your own Google Fonts imports.
- Token renames: `--gcds-color-grayscale-0`/`-1000` → `--gcds-color-white`/`-black`; the old `--gcds-color-blue-850`
  (#0535d2) → `--gcds-color-blue-vivid`; the old `--gcds-color-blue-900` (#26374a) → `--gcds-color-blue-muted`;
  orange and `red-flag` removed. `blue-850` and `blue-900` still exist as dark navy shades, so unmigrated code
  changes colour silently: search for them.
