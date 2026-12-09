---
name: gc-design-system
description: Build, style and review UI with the GC Design System (GCDS, design-system.canada.ca), the Government of Canada's design system. Covers the web components from @gcds-core/components (header, footer, buttons, notices, alerts, cards, grid, tables, form components, validation and the error summary), --gcds-* design tokens, colour and contrast, Lato and Noto Sans type, spacing and layout, CSS Shortcuts, self-hosted fonts, packages and upgrades, and the Canada.ca rules GCDS carries (Federal Identity Program signature and wordmark, mandatory elements by page type, official languages, WCAG 2.1 AA, the Canada.ca Content Style Guide in English and French). Use it whenever you add, change, style or review a page, layout, component, form, translation or UI copy built with GCDS; choose a component or pattern; check accessibility or bilingual parity; or install or upgrade GCDS. Includes an offline lookup and markup checker that read the installed package.
---

# GC Design System

GCDS is the Government of Canada's design system: Stencil web components (`@gcds-core/components`), design
tokens and fonts, carrying the Canada.ca brand, both official languages and WCAG 2.1 AA when used as intended.
Docs: https://design-system.canada.ca/en/ (French https://design-system.canada.ca/fr/). Built and maintained by the
Canadian Digital Service; source https://github.com/cds-snc/gcds-components.

**Source of truth, in order:** (1) the installed packages, through `scripts/gcds-lookup.mjs` (below); (2) the GCDS
docs site; (3) these references (GCDS 1.7.0, October 2026). The docs site has a few wrong examples; the references
flag them. Behaviour marked **1.7.0** in the references was read in the package source and isn't in the docs.

## Rules (every time)

1. **A GCDS component before your own markup.** Check `references/components.md` §1 ("Which component?"). Your CSS
   is layout glue between components, not a replacement for one.
2. **GCDS's own element and attribute names, as in its HTML examples**: `<gcds-notice notice-role="info">`.
   Attributes are strings: objects and arrays as JSON strings (`contextual-links='{"Contact us": "/contact"}'`),
   booleans present or left out, events with `addEventListener('gcdsChange', …)` (`references/components.md` §2).
3. **Check the API in the installed package** before using an attribute (`gcds-lookup.mjs props <tag>`) and check
   the markup after writing it (`gcds-lookup.mjs check <file>`): a missing required attribute can make a component
   render nothing.
4. **Tokens, not values.** Colours, type, spacing and sizes from `--gcds-*` tokens (global before palette). No hex
   values a token holds, no other fonts, no dark theme. A component is restyled only through its component tokens
   (`references/foundations.md`).
5. **Know what loads from other origins.** `gcds.css` imports Google Fonts and the icon font from the GCDS CDN;
   `gcds-topic-menu` fetches from canada.ca; `gcds-search` submits to canada.ca by default. Serve them yourself
   where a policy or CSP requires it (`references/setup.md` §4).
6. **Both official languages, in the same change.** Every page and string in English and French with equivalent
   content; `<html lang>` set; the language toggle links each page to its counterpart; French runs ~30% longer.
7. **Mandatory GC elements stay as GCDS draws them**: header (signature, language toggle, skip link), footer
   (wordmark, Terms and conditions, Privacy), date modified. Never modify, restyle or recolour the signature or
   wordmark.
8. **One h1, headings in order**; component heading tags (`notice-title-tag`, `card-title-tag`) follow the outline.
9. **Right feedback, right place**: notice for page content, alert for an event, error message and error summary for
   forms. Never colour alone.
10. **Buttons act, links go.** One primary or one start button per page; `button-role="secondary"` on the rest
    (primary is the default); `type="submit"` on submits.
11. **Plain language, sentence case**, the Canada.ca Content Style Guide in English and the Guide de rédaction in
    French (`references/canada-ca.md` §6–7).
12. **Look before you claim it's done**: the markup check, then the page in a browser in both languages, by
    keyboard, at 320px and wide, at 200% zoom, with an automated accessibility checker (axe). Say what you checked
    and what you didn't.

## Workflow for a UI change

1. **Requirements**: what is the person trying to do, on which page type? `references/canada-ca.md` §2–3.
2. **Component**: `references/components.md` §1, then its section; forms in `references/forms.md`.
3. **API**: `gcds-lookup.mjs props <tag>`.
4. **Style**: tokens (`references/foundations.md`; `gcds-lookup.mjs tokens|contrast`).
5. **French**: the French page and strings in the same change.
6. **Copy**: `references/canada-ca.md` §6–7, and each component's content rules.
7. **Check and verify**: `gcds-lookup.mjs check <files>`, then rule 12.

## Lookup script

Offline; reads the packages installed in the project. Run from the project root (needs Node.js).
```
node <skill-dir>/scripts/gcds-lookup.mjs <command> [args]
  version                 installed @gcds-core/* packages (flags deprecated @cdssnc/* ones)
  components [filter]     every component: tag and what it is for
  props <tag>             attributes (values, default, required), slots, events, methods, component tokens
  tokens [filter]         --gcds-* custom properties, var() resolved           tokens ^--gcds-(text|link|bg)-
  contrast <fg> <bg>      WCAG contrast of two tokens or hex colours            contrast text-secondary bg-light
  icons [filter]          gcds-icon names
  check <file>...         <gcds-…> markup in any text file (HTML comments and, in Markdown, code skipped):
                          unknown tags or attributes, missing required ones, values outside a component's list,
                          "false" on a boolean that's already false, invalid JSON values, radio/checkbox options
                          and table columns the component rejects,
                          and form structure (error summary, input and submit buttons inside a <form>,
                          novalidate on forms with GCDS fields)
```

## Cheat sheet

**Text** `--gcds-text-primary` #333 · `--gcds-text-secondary` #595959 · `--gcds-text-light` (on dark).
**Links** `--gcds-link-default` · `--gcds-link-hover` · `--gcds-link-visited` · `--gcds-link-light`.
**Backgrounds** `--gcds-bg-white` page · `--gcds-bg-light` alternative · `--gcds-bg-primary` Canada.ca blue ·
`--gcds-bg-dark`. **Borders** `--gcds-border-default`. **Danger** `--gcds-danger-text|border|background`.
**Focus** `--gcds-focus-border`, `--gcds-outline-width` (4px), focus only.
**Type** `font: var(--gcds-font-h1)` … `--gcds-font-h6`, `--gcds-font-text` (20px; `-mobile` 18px below 48em),
`--gcds-font-text-small`. Lato headings, Noto Sans text, Noto Sans Mono code. Lines ≤ 65ch.
**Spacing** `--gcds-spacing-{n}`, n/100 × 8px: `100` 8px · `200` 16 · `300` 24 · `400` 32 · `600` 48 · `800` 64.
Components take the bare number (`margin-bottom="300"`), CSS the token (`var(--gcds-spacing-300)`).
**Layout** `<gcds-container layout="page">` (1140px max, 90% on small screens, aligned with header and footer) ·
`<gcds-grid columns="1fr" columns-tablet="1fr 1fr" columns-desktop="1fr 1fr 1fr">` · breakpoints 48em, 64em.
**Frame** `<gcds-header lang-href="/fr/…" skip-to-href="#main-content">` (+ `gcds-breadcrumbs slot="breadcrumb"`) ·
`<main id="main-content">` or `<gcds-container id="main-content" layout="page" tag="main">` …
`<gcds-date-modified>YYYY-MM-DD</gcds-date-modified>` ·
`<gcds-footer display="full" contextual-heading="…" contextual-links='{"Contact us": "/contact"}'>`.
**Messages** `<gcds-notice notice-role="info|success|warning|danger" notice-title="…" notice-title-tag="h2">` ·
`<gcds-alert alert-role="…" heading="…">` (events only) · forms: field `error-message` + `<gcds-error-summary>`
inside the `<form novalidate>`.

## Review checklist (any UI change)

- [ ] GCDS components used where they exist; attributes checked against the installed version; `check` passes
- [ ] GCDS's names and attributes; JSON-string objects; booleans present or absent, never `"false"` when the
      default is already false
- [ ] Tokens, not values; no new fonts, no dark-mode styles; components restyled only via component tokens
- [ ] Other-origin requests known and acceptable (fonts, icons, topic menu, search)
- [ ] Header, footer, signature, wordmark, date modified present and unaltered; toggle points to this page in the
      other language
- [ ] French updated in the same change, equivalent, fitting; `lang` on other-language passages
- [ ] One h1, no skipped levels, component heading tags match the outline
- [ ] One primary or start button; others secondary; submits typed; actions are buttons, navigation is links
- [ ] Right feedback level; error messages specific and blame-free; nothing relies on colour alone
- [ ] Every field labelled; hints in `hint`, not placeholders; icons labelled only when alone
- [ ] Plain language, sentence case, link text says where it goes, Canada.ca date and number formats
- [ ] Checked in a browser: both languages, keyboard path, 320px to wide, 200% zoom, automated accessibility check

## References (read the one you need)

| File | Read when |
| --- | --- |
| `references/components.md` | choosing a component (**"Which component?"**, confusable pairs); how components behave (attributes, shadow DOM, language, events); the **mandatory header, footer, signature, toggle, date modified**; navigation, actions, messages, content and layout components, with 1.7.0 behaviour the docs miss |
| `references/forms.md` | anything with a form: which field component, form participation, **validation**, error message and **error summary**, content rules for labels, hints and errors, events and properties from a script |
| `references/foundations.md` | tokens, **colour and contrast**, type, spacing, layout and breakpoints, focus, **CSS Shortcuts**, restyling a component |
| `references/canada-ca.md` | who the rules apply to, **mandatory elements by page type**, Basic page anatomy, **official languages**, accessibility checklist, **writing rules in English and French**, URLs |
| `references/setup.md` | packages and deprecated names, the starter CLI, installing from npm or the CDN, **self-hosting the fonts**, editor support, upgrading and migrating from `@cdssnc/*` |
