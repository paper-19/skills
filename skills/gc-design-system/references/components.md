# Components: choosing one, using it, what it does for you

Docs: https://design-system.canada.ca/en/components/ (French https://design-system.canada.ca/fr/composants/). The
package also has `gcds-breadcrumbs-item`, `gcds-grid-col`, `gcds-nav-group`, `gcds-nav-link`, `gcds-tag` (no docs page
yet) and the internal `gcds-label` and `gcds-hint`.

**Attribute tables are not repeated here.** The installed package is the source of truth:
`node <skill-dir>/scripts/gcds-lookup.mjs props <tag>` lists every attribute (values, default,
required), slot, event, method and component token. This file holds what the package can't tell you: when to use a
component, its rules, and behaviour read in the package source (marked **not in the docs**).

Forms (`gcds-input`, `gcds-checkboxes`, error summary…) are in `forms.md`.

## Contents
1. Which component?
2. How every component behaves
3. Page frame (mandatory): header, footer, signature, language toggle, date modified
4. Navigation: breadcrumbs, top nav, side nav, theme and topic menu, search, pagination
5. Actions and messages: button, link, alert, notice, details, card
6. Content and layout: heading, text, container, grid, icon, tag, screenreader-only, stepper, table

## 1. Which component?

| The person needs to… | Use | Not |
| --- | --- | --- |
| know whose site this is, switch language, skip to content | `gcds-header` (signature, toggle, skip link built in) | your own header |
| reach Canada.ca links, terms, privacy; see the wordmark | `gcds-footer` | your own footer |
| know when the page last changed | `gcds-date-modified` | a "Last updated" paragraph |
| see where the page sits in the site | `gcds-breadcrumbs` in the header's `breadcrumb` slot | a list of links |
| move between a site's main sections | `gcds-top-nav` (≤ 2 levels) or `gcds-side-nav` (≤ 3 levels) | |
| search | `gcds-search` in the header's `search` slot | `gcds-input type="search"` in the header |
| move through a long, divided set of pages | `gcds-pagination` | a stepper |
| see which step of a multi-page process they're on | `gcds-stepper` | pagination |
| act (submit, save, delete, start) | `gcds-button` | a link |
| go somewhere (page, section, file, email, phone) | `gcds-link` | a button (except a start link: `gcds-button type="link"`) |
| learn of something that just happened (saved, failed, expiring) | `gcds-alert` | a notice |
| notice something that's part of the page from the start | `gcds-notice` | an alert, a Markdown blockquote or bold text for anything that matters |
| open optional, secondary content | `gcds-details` (GCDS's accordion) | nested details, details for essential content |
| pick one of several related destinations, each with a summary | `gcds-card` in a `gcds-grid` | cards for Canada.ca landing/theme doormats |
| see an item's category or status at a glance | `gcds-tag` | a button, a filter, colour alone |
| read a heading or paragraph in GCDS type | `gcds-heading`, `gcds-text` | bold text as a heading |
| hear context sighted people get visually | `gcds-sr-only` | `aria-label` in the other language |
| compare records with shared attributes | `gcds-table` | a grid of cards |
| fix form problems | error message on the field + `gcds-error-summary` in the form | alert or notice (see `forms.md`) |

Confusable pairs:
- **Alert vs notice.** Alert: event-driven, appears in response to an action or system event, can be dismissed,
  announced by screen readers. Notice: part of the content, there when the page loads, not dismissible, has a real
  heading. "Avoid using an alert for messages that are part of the page content and are already there when the page
  loads. Use a notice instead." Neither goes inside a form component.
- **Button vs link.** Links for navigation (pages, sections, external sites, email, phone, downloads); buttons for
  actions that change data or state. `gcds-button type="link"` is for a navigation call to action (a start link);
  inside text or navigation use `gcds-link`.
- **Primary vs start button.** One primary per page, or one start; never both.
- **Container vs grid.** Container: one column with a set width. Grid: responsive columns.
- **Stepper vs pagination.** Stepper for a sequential process; pagination for a range of pages that isn't one.
- **Table vs cards vs list.** Table for items sharing attributes, to compare; a plain list for items that don't.

No GCDS component exists for: tabs, modal dialog, date picker, banner, accordion group (use details), tooltip,
progress bar, charts. "Something missing?" → your own markup, styled with GCDS tokens (`foundations.md`), keeping
WCAG and the content rules; the docs' "Get involved" page takes component requests.

## 2. How every component behaves

- **Shadow DOM.** Page CSS can't reach inside. Restyle only through component tokens (`--gcds-<component>-*`, listed
  by `props <tag>`; set them on the element, an ancestor or `:root`) and the few CSS parts (`button` on gcds-button
  and gcds-search, `link` on gcds-link, `text` on gcds-text, `input` on gcds-input, `select` and `wrapper` on
  gcds-select). Slotted light-DOM children take page CSS.
- **Language** comes from the element's own `lang`, else the nearest ancestor's (crossing shadow roots), else
  English; any value starting `fr` gives French. `<html lang="fr-CA">` is enough. Components watch only their own
  `lang` attribute, not the page's. There is no `lang` prop to set for language; use the attribute only for a
  passage in the other language.
- **Attributes are strings** and are parsed:
  - boolean: absent or `"false"` → false; present (`open`, `open=""`) or any other value → true;
  - number: `parseFloat` (`current-step="2"`);
  - object or array (`contextual-links`, `options`, `columns`, `suggested`, `error-links`): a **JSON string**,
    straight double quotes, so wrap the attribute in single quotes: `contextual-links='{"Contact us": "/contact"}'`.
    Invalid JSON throws or logs an error and the part renders nothing. Several docs examples are not valid JSON
    (search `suggested`, table `columns`, footer link format): don't copy them. `gcds-lookup.mjs check` parses every
    JSON attribute value, and the option shapes of radios and checkboxes and the columns of a table.
- **Required props.** Some components render **nothing** and log "Render error, please check required properties":
  notice without `notice-role`, `notice-title` or a valid `notice-title-tag`, or with no content; card without
  `href` or `card-title`; stepper with an empty slot or impossible steps; radios and checkboxes with invalid
  options; date modified when empty. Others render wrongly (a notice with an unknown role gets no icon and an
  "undefined" prefix), reset an invalid value to the default (button, link, grid, text, icon size) or just log
  (heading `tag`, icon `name`). Run `gcds-lookup.mjs check <file>` before building.
- **Events** are `gcds…` CustomEvents that bubble, cross shadow roots and are cancelable; `preventDefault()` on
  `gcdsClick` stops a link or a details toggle, on `gcdsDismiss` keeps an alert open. Header, footer, language toggle
  and breadcrumb items declare focus/blur/click events but only relay those of their inner links.
- **ARIA passthrough.** `aria-*` attributes on `gcds-button`, `gcds-link`, `gcds-fieldset` and the form fields
  (input, textarea, select, file uploader) move to the inner element.
- **Breakpoints** inside components: mobile `< 48em`, tablet `≥ 48em` (768px), desktop `≥ 64em` (1024px).
- **Icons and fonts** come from `gcds.css`, which loads them from Google Fonts and `cdn.design-system.canada.ca`
  unless the site serves them itself (`setup.md` §4).
- **Testing and the DOM.** What a component draws is in its shadow root: count `gcds-heading[tag="h1"]` rather
  than `h1`, read accessible names and roles (the accessibility tree) rather than inner markup, and expect a few components to add light-DOM children of their own (card, table).

## 3. Page frame (mandatory)

On every Government of Canada page: header (signature, language toggle, skip link), footer (wordmark, Terms and
conditions, Privacy), date modified. Canada.ca adds more by page type; `canada-ca.md` §2 has the full table.

### gcds-header
The GC-branded header landmark (`role="banner"`: don't wrap it in `<header>`). Required: `lang-href` (this page in
the other official language; it renders the language toggle) and `skip-to-href` (the `id` of `<main>`, such as
`#main-content`; the target must exist).
- Built in: skip link (hidden until focused; keep it first or second in the tab order), signature (linked to
  Canada.ca in the page language; `signature-has-link="false"` only where Canada.ca allows, such as transactional
  pages), language toggle (top right), divider.
- Slots: `skip-to-nav` (replaces the default skip link), `banner` (site-wide message across the top), `toggle` (a
  replacement `gcds-lang-toggle`), `signature` (a replacement `gcds-signature`), `search` (`gcds-search`), `menu`
  (`gcds-top-nav` or `gcds-topic-menu`), `breadcrumb` (`gcds-breadcrumbs`), `account` (a `gcds-button`, styled as the
  Canada.ca contextual "Sign in" button; label "Sign in"/"Sign out", ≤ 12 characters on small screens).
- **Not in the docs:** the documented `signature-variant` attribute doesn't exist; the header always draws the colour
  signature (a white one needs `<gcds-signature slot="signature" variant="white" has-link>`, and Canada.ca forbids
  it). Its bottom margin is `!important` inside the shadow root: change it with `--gcds-header-margin`, not
  `margin`. The docs' `alignment="right"` on top nav is invalid (`start | end`).
- Canada.ca standard and campaign pages: signature linked to Canada.ca, toggle, search, breadcrumbs starting at
  Canada.ca, skip link, divider, white background. Never modify, stretch or recolour the signature.

### gcds-footer
The GC-branded footer landmark (`role="contentinfo"`). Three bands:
- **Contextual band** (optional, all pages): renders only when **both** `contextual-heading` and
  `contextual-links` are set. The heading names the organization, theme or program and labels the band's `nav`; up
  to 3 links (extra ones are silently dropped) people expect in a footer: "Contact us", "Careers", "News". A set
  of rescue links for a group of pages, not a single page; never duplicates main band links.
- **Main band** (`display="full"`): Government of Canada links and the 19 theme links, fixed. **Mandatory on
  Canada.ca standard pages**, optional elsewhere. The default `display` is `compact` (no main band).
- **Sub-footer** (always): wordmark (bottom right) and Social media, Mobile applications, About Canada.ca, Terms and
  conditions, Privacy, in the page language. `sub-links` **replaces all five** (max 5); if you set it, keep your own
  "Terms and conditions" (French "Avis") and "Privacy" ("Confidentialité"). Social media, Mobile applications and
  About Canada.ca may be dropped on transactional and campaign pages; on transactional pages Terms and Privacy
  must not end the person's session.
- **Not in the docs:** no "Top of page" link is rendered; the wordmark is always the colour variant. Before 1.8.0 the
  landmark is labelled "Footer" in both languages (a GCDS bug: upgrade). Never modify the wordmark.

### gcds-signature
The FIP signature (`type="signature"`, header) or Canada wordmark (`type="wordmark"`, footer). The header and footer
draw it; use the element only in their slots or a custom frame. English-first on English pages, French-first on
French pages (from `lang`); alt text "Government of Canada" / "Gouvernement du Canada". `has-link` links the
signature to Canada.ca in the page language. `variant="white"` only for contrast needs (dark backgrounds),
applied identically to signature and wordmark, never on Canada.ca; the flag stays red.

### gcds-lang-toggle
A link to the **same page** in the other official language, so people keep their place. With `gcds-header`, set
`lang-href` instead; don't add a second toggle. Text is automatic ("Français" on English pages, "English" on French
pages; "FR"/"EN" abbreviations on small screens) under a hidden `h2` "Language selection". English and French only;
links to other languages go in the content. Legacy applications may omit it only when switching would lose the
person's data; new ones must support it.

### gcds-date-modified
The date the page last changed meaningfully (or, `type="version"`, an application's version) in the slot:
`<gcds-date-modified>2026-10-27</gcds-date-modified>`. Format `YYYY-MM-DD` in both languages. Place it left-aligned
at the end of the main content, before the footer, in the same place on every page, below any page feedback tool.
Update it for significant content changes or a full content review, not typos or code. **Not in the docs:** an empty element
renders nothing and logs an error; no date validation; label "Date modified:" / "Date de modification :".

## 4. Navigation

### gcds-breadcrumbs, gcds-breadcrumbs-item
The path to the current page through its parents. Required on Canada.ca standard and campaign pages (in the
header's `breadcrumb` slot, below the divider, left); optional elsewhere; never on transactional pages, error (404)
pages, or pages in both languages at once.
- The first link defaults to Canada.ca (`https://www.canada.ca/en.html` or `/fr.html`); `hide-canada-link` removes it
  for transactional and stand-alone sites, which then start at their home page.
- Parents only: leave out the current page (its title is the h1 just below). At most 5 links (Canada.ca + home + 3
  parents). Ordered by hierarchy, each unique, short (ideally under 20 characters). Never generated from how the
  person arrived. Not for progress through a task.
- Each item: `<gcds-breadcrumbs-item href="/en/services">Services</gcds-breadcrumbs-item>` (`href` required).
- **Not in the docs:** nav label "Breadcrumb" / "Chemin de navigation"; no "You are here:" hidden text and no `aria-current`.

### gcds-top-nav (+ gcds-nav-group, gcds-nav-link)
Horizontal site navigation, optional, on every page in the header's `menu` slot. `label` (required) names the
landmark. Home link in the `home` slot (`<gcds-nav-link slot="home" href="/">Site name</gcds-nav-link>`; on mobile it
doesn't link). Top-level `gcds-nav-link`s and `gcds-nav-group`s (`open-trigger`, `menu-label` required) of 2–5
links, at most 7. `current` on the link for this page sets `aria-current="page"`.
- **Not in the docs:** only 2 levels: a group nested in a group inside a top nav **removes itself from the page**; `open` on a
  group directly in the top nav is reset to closed; `alignment` is `start | end`. The landmark name gets a long
  keyboard-instructions sentence appended. Below 48em (64em before 1.7.1) it collapses behind a "Menu" button;
  opening that menu fixes `body` position.

### gcds-side-nav
Vertical navigation on the left, up to 3 levels, for documentation-like products with many sections. `label`
required; `home` slot as in top nav (without one, `label` shows as a visible heading). Groups expand and collapse,
`open` works here. Order top level by priority, group like items, alphabetical for known-item lookup, sequential for
processes. Keep it consistent with breadcrumbs.
- **Not in the docs:** below 48em (768px; 64em before 1.7.1) it collapses behind a "Menu" button and opens over the page with a "Close" /
  « Fermer » button; the landmark name gets the same long keyboard-instructions sentence as the top nav.

### gcds-topic-menu
Canada.ca's theme and topic menu, in the header's `menu` slot. Canada.ca makes it mandatory on standard pages
(removable when analytics show under 1% use, with conditions) and theme and topic pages; GCDS lists no requirement.
**Security: before 1.7.1 it puts HTML fetched from canada.ca into the page without sanitizing it: upgrade.**
**Not in the docs:** at load it **fetches** `https://www.canada.ca/content/dam/canada/sitemenu/sitemenu-v2-<lang>.html`
and injects it (falling back to a bundled copy), so it breaks a "nothing from other origins" policy or a strict CSP.
Content isn't yours to change; `home` only on the Canada.ca home page. Not for non-Canada.ca sites.

### gcds-search
Search box, in the header's `search` slot (below the toggle, beside the signature; below both on mobile).
Required on Canada.ca standard and campaign pages, with default GC Search indexing.
- **Defaults search Canada.ca:** `action` `/sr/srb.html` resolves to `https://www.canada.ca/<lang>/sr/srb.html`;
  `method` `get`, `name` `q`. Set `action` (and `method`) to your own endpoint for a local index; `gcdsSubmit` is
  cancelable for client-side search.
- `placeholder` is only the scope name: the component writes "Search {placeholder}" / "Rechercher dans
  {placeholder}" as both placeholder and hidden label. Canada.ca: `placeholder="Canada.ca"`; an institution:
  its name, avoiding acronyms.
- `suggested` must be a JSON array string (`suggested='["tax","benefits"]'`); the docs' single-quoted example fails.
- A search of other datasets goes in the page content, not the header.

### gcds-pagination
Divides very long content or results into linked pages. `label` required: it names the landmark and ends each
numbered link's name ("Page 3 of 15 of {label}"), so make it read well ("Search results"). Previous and next are
named "Next: Page 4 of 15" (before 1.8.0, "Next page: Page 4 of 15 of {label}": tests that find them by name change).
- `display="simple"` (2–5 pages, a sequence): `previous-href`/`next-href` with `previous-label`/`next-label` (the
  adjacent page title, or "2 of 3"); leave out `previous-href` on the first page and `next-href` on the last.
- `display="list"` (many pages; default): `total-pages`, `current-page`. **Not in the docs:** without `url`, page links are
  `javascript:void(0)` and do nothing unless you handle `gcdsClick` (detail `{page, href}`); `url` builds only
  `?query#fragment` hrefs (keys with `::offset`/`::match` modifiers), never path URLs like `/page/2`. For path-based
  pages use simple display.
- Place it under the content, left-aligned; important content on the first pages.

## 5. Actions and messages

### gcds-button
For an action. Label: a verb or verb + noun ("Submit", "Get estimate"), sentence case, literal, unique on the page.
- `button-role`: `primary` (**the default**: one per page, the main action), `secondary` (supporting actions; set
  it on every other button), `danger` (delete, clear, hard to reverse; confirm permanent actions), `start` (begins a
  task, larger, alone, once per page, never with a primary).
- `type`: `button` (**default**), `submit`, `reset` (sparingly), `link` (renders `<a>`; with `href`, `target`, `rel`,
  `download`; `disabled` is ignored).
- `size="small"` only where space is tight (AA but not AAA target size); `start` is always regular.
- `disabled` sparingly; prefer letting people submit and showing error messages.
- **Not in the docs:** `submit`/`reset` work by adding a hidden native button to `closest('form')`, so the gcds-button must be
  inside the `<form>` in the light DOM; `value` is sent only with a `name` and only by the clicked button.
  `target="_blank"` adds an external icon with "Opens in a new tab." `button-id` sets the inner element's id (the
  docs example wrongly uses `id`). Full width below 30rem.

### gcds-link
For navigation. Link text says where it goes, most important words first, about 60 characters (never over 80;
French runs ~30% longer); never "click here", "read more", "home". Few links per paragraph; several related links go
in a list. Avoid external links mid-task and avoid new tabs.
- `href` required. Downloads: `download`, with file type and size in the text, outside paragraphs:
  `<gcds-link href="/files/guide.pdf" download>Guide 2026 (PDF, 1.5 MB)</gcds-link>`. `mailto:` and `tel:` get icons.
  `link-role="light"` on dark backgrounds (check contrast); `display="block"`; `size`.
- **Not in the docs:** `external` (and `target="_blank"` alone) adds an external icon **and forces `target="_blank"` and
  `rel="noopener noreferrer"`**: it opens a new tab, which the design guidance warns against. Each icon adds
  hidden text to the link's name ("(Opens destination in a new tab.)", "(Attempts to download a file to the
  device.)", …), translated by `lang`.

### gcds-alert
An event-driven message (`heading` required, `alert-role` `info` default, `success`, `warning`, `danger`).
- Warning and danger use `role="alert"` (interrupts the screen reader): only for important, time-sensitive messages.
  Info and success use `role="status"` (polite).
- Place it inline next to the action that caused it, or at the top of the page for server or page-load events. One
  at a time; combine or pick the highest priority. Title carries the key message; body at most two sentences,
  complementary, with the next step or a link.
- Dismiss button (default shown; `hide-close-btn` hides it): keep it when people can continue without acting
  (often info, success); remove it when they must resolve the issue (often danger).
- **Not in the docs:** the heading is bold text, **not a heading element**; dismissal can't be undone (no reopen method);
  `container` works only with `is-fixed`, and `is-fixed` is `position: sticky` at the top. Info and success alerts
  are announced through a shared live region, whether present at load or added later.

### gcds-notice
A prominent message that's part of the page (all three required: `notice-role` `info|success|warning|danger`,
`notice-title`, `notice-title-tag` `h2`–`h5`, from the page outline; the font size doesn't change). Body in the slot,
ideally three sentences or fewer, linking to details elsewhere. Use words in the title that match the role
("Warning", "Success"). Few per page; remove when no longer needed. Place it where you'd place an important
paragraph, often at the top of the page or section; never inside a form component.
- **Not in the docs:** renders nothing when the slot is empty or a required prop is missing; screen readers hear a prefix
  ("Warning: ", "Avertissement : ") before the title.
- Write the body as `<gcds-text>` children.

### gcds-details
GCDS's accordion: a button that shows or hides secondary content. `details-title` required; `open` to start
expanded (consider opening the first of a set). Titles specific and distinct ("Maximum coverage for your physio
benefit", not "Read more"); warn in the title before sensitive content. Never nest details; don't hide essential
content or a long run of paragraphs; consider subheadings instead.
- **Not in the docs:** a native `<details>` holds the content, so find-in-page opens it; details open when printing (on the
  window's `beforeprint` event, which print emulation in a test browser doesn't fire: dispatch it) and close again
  after; `toggle()` method; `gcdsClick` has no detail. In print the panel's screen border (an absolutely placed
  `:before`) can hang from the top of the page: `@media print { gcds-details { --gcds-details-panel-border-width: 0; } }`.

### gcds-card
A box that is **one link** (`card-title` and `href` required) with optional `description` (or richer content in the
default slot), `badge` (≤ 20 characters: "New", "Updated"…), image (`img-src`, `img-alt`; no alt = decorative).
- Set `card-title-tag` (`h3`–`h6`) from the outline; without it the title isn't a heading.
- No interactive elements in the slot. Group cards in a `gcds-grid` (2–3 per row on desktop, 1 on mobile) with the
  same parts on each card. On Canada.ca, not a substitute for the landing and theme page doormats.
- `slot="title"` (1.6.0+) for a rich title (`<abbr>`, `<em>`, an icon).
- **Not in the docs:** `rel` and `target` are **dropped when `card-title-tag` is set**; a badge over 20 characters hides only
  the badge; once registered the card adds `<span data-gcds-text-mirror>` children to its light DOM holding its title
  and description (the slotted, visible text: expect them in tests and DOM snapshots); max width 34.125rem. Focus
  shows on the whole card (`:focus-within`), not on the link inside it.

## 6. Content and layout

### gcds-heading
`tag` (`h1`–`h6`) required. One h1 per page; one h2 per section; no skipped levels; sentence case; distinct and
descriptive. Character limits by level (31 for h1 to 57 for h6; keep `character-limit`). Margins: bottom 300; top 0
for h1, 600 for h2–h6. `heading-role` `primary|secondary|light`. The h1 gets Canada.ca's red bar.

### gcds-text
A paragraph in GCDS type (`<p>`; `size="small"` wraps it in `<small>` for captions and footnotes). Max 65 characters
per line by default. `text-role` `primary|secondary|light`; `margin-top`/`margin-bottom` (default 0 / 300); `display`.
- Bold (`<strong>`) for emphasis, not as a heading; italics only for legal references, other-language words and
  titles of works; underline only for links; monospace for code and file names.
- **Not in the docs:** `character-limit="false"` **removes** the 65ch cap (the docs say it shortens lines); there is no `code`
  styling inside gcds-text (the docs say there is); the wrapper is always a `<p>`, so don't slot lists or headings.

### gcds-container
A single-column box with a set width. `layout="page"` aligns content with the header and footer (max 71.25rem
(1140px), centred, 90% wide on small screens; `size` and `alignment` are then ignored). Otherwise `size`
(`full` default, `xl` 1140px, `lg` 992, `md` 768, `sm` 480, `xs` 320), `alignment`, `border`, `margin`/`padding`
(spacing values), `tag` (any element name, unvalidated). Keep text under 65 characters per line.

### gcds-grid (+ gcds-grid-col)
Responsive columns. `columns`, `columns-tablet` (≥ 48em), `columns-desktop` (≥ 64em) take **CSS
`grid-template-columns` strings** (`"1fr 1fr"`, `"repeat(auto-fit, minmax(6.25rem, 18.75rem))"`), not counts.
`gap` (`150`–`800`, default 300; also `-tablet`, `-desktop`), `tag` (`div` default, `ul`, `ol`, `section`, `article`,
`aside`, `nav`, `main`, `dl`: use `ul` for a list of cards, with each child as a list item; the list is in its
shadow root, so an HTML validator rejects the `<li>`s, and a site that validates its HTML uses its own `<ul>`), `equal-row-height`,
alignment props. Mobile one column; tablet one or two; desktop three or four.
- **Not in the docs:** with no `columns*` attribute the grid becomes a 6/12-column system for `gcds-grid-col` children
  (`tablet` 1–6, `desktop` 1–12; undocumented on the site); `container` wraps it in a container, and `alignment`
  only works together with `container`.

### gcds-icon
`name` required (the names: `gcds-lookup.mjs icons`). Pair it with text; alone only when universally
understood (search). Decorative by default (`aria-hidden`); give `label` only when there is no accompanying text.
Size to the text (`size` `text-small`, `text`, `h6`…`h1`, `inherit` default). Interactive icon without text: at
least 24×24px, ideally 44×44. Glyphs are the `gcds-icons` font.

### gcds-tag
A static label that categorizes or describes an item (1.8.0+; no docs page yet, so all of this is from the package).
Text in the slot; `color` (`gray` default, `blue`, `green`, `purple`, `red`, `yellow`), `size` (`regular`, `small`).
- Colours are decorative: the words carry the meaning. It isn't a link, button or filter, and has no click event.
- Over about 20 characters the text is cut off, and the tag becomes focusable with the full text in a tooltip: keep it
  short. For "New" or "Updated" on a card, use the card's `badge`.

### gcds-sr-only
Text only assistive technology reads. `tag` `p` (default), `span` (inside links, buttons, headings), `h1`–`h6`.
Brief; only for information the design gives visually; don't duplicate alt text. For a passage in the other
language, put `lang` on it rather than using `aria-label` (some assistive technologies read `aria-label` in the
page's language).

### gcds-stepper
"Step 2 of 4" before the step title, as one heading. `current-step`, `total-steps` required; `tag` `h1`|`h2`|`h3`
(default h2) from the outline; the step title in the slot, always. **Not in the docs:** renders nothing when empty, when
`current-step` < 1 or > `total-steps`.

### gcds-table
Data in rows and columns, with optional sort, filter and pagination. `columns` and `data` (JSON strings), caption in
`slot="caption"` (always: it names the table), `sort`, `filter`, `pagination`, `pagination-size`,
`pagination-size-options`.
- Column objects: `{"field": "amount", "header": "Amount ($)", "alignment": "end", "sort": true,
  "sortDirection": "desc", "rowHeader": false, "slotted": false}`; data rows are objects keyed by `field` (extra keys
  ignored). Valid JSON only (the docs' slotted example isn't).
- At least one header; no merged cells or multi-level headers; units in headers; left-align text and
  non-quantitative numbers, right-align quantities; "Not applicable" rather than empty cells; unique captions.
  On mobile, columns become labelled rows: better for lookup than comparison.
- Custom cell markup: `<template slot="cell:<field>">` with `data-bind="<field>"` / `data-bind-<attr>="<field>"` on its
  first element; a plain `slot="cell:x"` element is never shown. Cell values are text, not HTML.
- **Not in the docs:** field names must not contain `-` (the sort dialog splits on it; use `snake_case`); `sortDirection`
  applies only when sorting is on; one sort column at a time; `getVisibleRows()` method; `gcdsTableStateChange`
  fires only when the visible rows change. Built on a native `<dialog>` for filter and sort.
