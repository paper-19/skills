# Canada.ca rules: page anatomy, mandatory elements, languages, accessibility, writing

Sources: Canada.ca Specifications (https://design.canada.ca/specifications.html; mandatory elements
https://design.canada.ca/specifications/mandatory-elements.html; who has to use the design
https://design.canada.ca/specifications/usage-canadaca-design.html), common design patterns (for example the global
header, https://design.canada.ca/common-design-patterns/global-header.html), latest changes
(https://design.canada.ca/about/latest-changes.html), Content Style Guide (https://design.canada.ca/style-guide/,
French https://conception.canada.ca/guide-redaction/), GCDS page templates
(https://design-system.canada.ca/en/page-templates/). The Treasury Board policy texts themselves couldn't be read
for this skill; where a rule comes only from them it's marked as such.

## Contents
1. Who the rules apply to
2. Mandatory elements by page type
3. Page anatomy (the Basic page)
4. Official languages
5. Accessibility
6. Writing in English (Content Style Guide)
7. Writing in French (Guide de rédaction)
8. URLs

## 1. Who the rules apply to

- The Canada.ca design is mandatory for the public-facing websites and services of departments and organizations in
  Schedules I, I.1 and II of the Financial Administration Act, on any domain or platform (Standard on External-facing
  Websites and Mobile Applications, Appendix D of the Directive on the Management of Communications and Federal
  Identity).
- The Canada.ca design "may not be applied or replicated" on internal-facing websites and services, by Government of
  Canada institutions not subject to the Directive on the Management of Communications, or by organizations outside
  the Government of Canada (design.canada.ca, "Who has to use the Canada.ca design", 2025-04-22). The page doesn't
  say how far "the design" reaches into GCDS's header and footer for an internal application: check with your
  institution's web or communications team what its internal sites use.
- GCDS itself is "for the sole use of Canadian federal departments, agencies, and other portions of the federal public
  administration", and its users are responsible for using the Government of Canada's official symbols (signature,
  wordmark) only where legally authorized. A demo or third-party site shouldn't present itself as an official GC site.
- GCDS components carry the mandatory Canada.ca elements by default (aligned with the Canada.ca Specifications and
  the Federal Identity Program in 2025, with the Digital Transformation Office and Principal Publisher); deviations
  from GCDS guidance need user research and a strong rationale. GCDS helps meet the Specifications but doesn't
  replace them: the Directive on the Management of Communications still requires them. GCDS aims to replace the
  older design systems gradually and can be used alongside GCWeb (WET).

## 2. Mandatory elements by page type

- **Standard page**: people can navigate away without losing data, errors or their session (most content and
  documentation pages).
- **Transactional page**: an interactive task where leaving could lose data, trigger errors or end the session.
- **Campaign page**: landing page for an external marketing or advertising campaign.

| Element | GCDS | Standard | Transactional | Campaign |
| --- | --- | --- | --- | --- |
| GC signature, linked to Canada.ca | header (built in) | mandatory | mandatory (link optional) | mandatory |
| Language toggle | header `lang-href` | mandatory | mandatory¹ | mandatory |
| Skip-to-content link | header `skip-to-href` | required by GCDS on every GC site | | |
| Site search box (GC Search) | `gcds-search slot="search"` | mandatory | optional | mandatory |
| Divider line, white background | header (built in) | mandatory | mandatory | mandatory |
| Theme and topic menu | `gcds-topic-menu slot="menu"` | mandatory² | optional (not recommended) | optional |
| Breadcrumbs, first link Canada.ca | `gcds-breadcrumbs slot="breadcrumb"` | mandatory | optional (first link "Home" or the application) | mandatory |
| Sign in button | `gcds-button slot="account"` | optional | optional | optional |
| Footer contextual band (≤ 3 links) | `contextual-heading` + `contextual-links` | optional | optional | optional |
| Footer main band | `display="full"` | mandatory | optional | optional |
| Sub-footer with wordmark, Terms and conditions, Privacy | footer (built in) | mandatory, all 5 links | mandatory (Social media, Mobile apps, About Canada.ca may go) | mandatory (same) |
| Date modified (YYYY-MM-DD) | `gcds-date-modified` | mandatory | mandatory (or a version number in applications) | mandatory |
| Page feedback ("GC Feedback") | (none) | optional, only if monitored and acted on, before the date | | |

¹ New transactional applications must support switching language; legacy ones may omit the toggle only where
switching loses data. ² Removable from a standard page or group when analytics show under 1% use (with conditions), and not needed on a
standard page adopting the design for the first time;
mandatory on theme and topic pages; it will eventually be retired. No breadcrumbs on error pages or pages in both
languages at once.

Never customize mandatory elements beyond their guidance: the flag is always red, the signature and wordmark are
never modified, the first breadcrumb on standard and campaign pages is "Canada.ca", the main band's links never
change, the wordmark sits bottom right. The "Share this page" and "Report a problem" patterns have been removed from
the Canada.ca design (Report a problem is being decommissioned: don't add it).

## 3. Page anatomy (the Basic page)

GCDS's Basic page template is now Canada.ca's basic page:
1. `<html lang="en">` (or `fr`) `dir="ltr"`, `<meta charset>`, viewport, `<meta name="description">` (one or two
   sentences), `<title>` (the h1, unique).
2. `<gcds-header lang-href="/fr/…" skip-to-href="#main-content">` with `gcds-search` and `gcds-breadcrumbs` slotted
   (Canada.ca standard pages).
3. `<gcds-container id="main-content" layout="page" tag="main">`: one `<gcds-heading tag="h1">`, sections with h2 and
   h3, `<gcds-text>`. Pages with four or more sections get an "On this page" list of anchor links after the h1.
4. At the end of main: (page feedback, then) `<gcds-date-modified>`.
5. `<gcds-footer display="full" …>`.

Content rules for every page: one h1 for the page title, h2 for sections, h3 within, no skipped levels; a heading
roughly every 200 words; each heading followed by text, not another heading; headings short, key words first,
meaningful alone, no ending punctuation.

## 4. Official languages

- Everything public is in English and French, **equivalent content of equal quality**, professionally translated,
  following each language's conventions; images, media and transcripts bilingual or with equivalent information.
  Both versions are published **at the same time**. (The Directive on Official Languages for Communications and
  Services couldn't be read for this skill; the rule is stated in the 2012 Directive on the Use of Official Languages
  on Web Sites it replaced, "of equal quality and … available simultaneously", and in current federal guidance:
  Service Canada's official languages cheat sheet and Justice Canada's official languages reviews.)
- Each page links to **its counterpart** through the language toggle, not to the other home page. The toggle is
  English and French only.
- `<html lang>` is set on every page (GCDS components take their language from it); a passage in another language
  gets its own `lang` attribute.
- Links to content in the other language say so: "(French only)" / « (en anglais seulement) », the title untranslated,
  `lang`/`hreflang` on the link.
- French runs about 30% longer: layouts, buttons, headings and link text must allow it.
- Alphabetical lists are sorted in each language separately; never translate a URL keyword into the other language's
  page (URLs are unilingual, §8).
- Built-in component text (toggle, footer, error messages, labels like "Date modified") switches automatically with
  `lang`; all author text (labels, hints, error messages, titles, alt text) is yours to translate.

## 5. Accessibility

Target: **WCAG 2.1 AA** (GCDS components meet it; the Treasury Board's Standard on Web Accessibility is under
review, and departments are encouraged to follow EN 301 549 / WCAG 2.1 AA). Canada.ca also asks for **7:1** text
contrast on any non-white background, and GCDS meets AAA for target size and text spacing.

Checklist for a page:
- Structure: landmarks from the header, `main`, footer; one h1; headings in order; lists as lists; tables with
  headers and captions; skip link working.
- Keyboard: everything reachable and operable by keyboard, in a logical order; focus always visible; no traps; a
  scrolling region (wide table) focusable.
- Text alternatives: functional images get alt text (about 140 characters, describing what matters, no "image
  of"); decorative images `alt=""`; no meaningful text inside images; complex images get a long description;
  audio and video get transcripts (and captions).
- Colour and contrast: 4.5:1 text, 3:1 large text and UI parts; never colour alone (status words and icons).
- Forms: labels, hints, specific error messages, error summary (`forms.md`).
- Language: `lang` on the page and on other-language passages.
- Links: descriptive, unique for unique destinations, with file type and size for downloads, no "click here".
- Motion: respect `prefers-reduced-motion`; nothing flashes.
- Test with automated tools (axe, in the browser or a test runner), then the keyboard, a screen reader, 200% and 400% zoom, and, for
  real assurance, people who use assistive technology.

## 6. Writing in English (Content Style Guide)

Mandatory for public-facing GC content; it takes priority over other guides for online content.
- **Plain language** (required by the Directive on the Management of Communications). Task first, inverted pyramid,
  no welcome text. Sentences under 15 to 20 words, one idea; paragraphs of one idea, at most three sentences; a series
  of two or more items becomes a list. Familiar words: ask (not request), must (not shall), to (not in order to),
  before (not prior to), get (not obtain). Active voice; positive form, except for serious consequences ("Do not…",
  no contraction). Verbs, not nouns made from verbs; no noun strings, jargon, idioms or metaphors. Explain a
  necessary technical term. Don't name an act when a plain description works.
- **Tone**: direct, informative, conversational, professional. "You" for the reader; "your" in titles, links and labels
  when the thing is theirs ("Change your address"), no article otherwise ("Start a new business"); never "I" or "my"
  ("Renew your passport", not "How do I renew my passport?"). "We" for the Government of Canada; name the
  institution when it matters. "must" for legal requirements, "need to" for administrative ones, "may" for permission.
- **Capitals**: sentence case for titles, headings, table captions and headers, labels, buttons; no ending
  punctuation on them (question marks only in forms, wizards, surveys). Capitalize proper names ("Government of
  Canada"), lowercase short forms ("the department"). No all caps.
- **Lists**: about seven items at most, parallel, one idea each, no ending punctuation; capitalize items that stand
  alone, lowercase items that complete a lead-in; numbered for steps or order.
- **Emphasis**: bold sparingly; italics only for legal references, other-language words and titles of works;
  underline only for links; don't combine.
- **Symbols and numbers**: "and", not "&"; 20%; $100; digits for 10 and over, data, steps, ages, dates, times,
  addresses, phone numbers, and comparisons; words for zero to nine in running text and at the start of a sentence;
  "first" to "ninth" spelled out, then 10th.
- **Dates and times**: "July 31, 2016" (no ordinals); `YYYY-MM-DD` only where space is tight, explained nearby (date
  modified is the standing exception); ranges with "to" ("March 29 to April 4"; en dash only for year spans:
  2024–2025); "4:30 pm", "9 am to 5 pm".
- **Phone and email**: 1-800-622-6232 (non-breaking hyphens), "613-999-9900 ext. 123"; email addresses written in full,
  lower case, as links, not "Email us".
- **Abbreviations**: spell out at first use with the short form in parentheses; prefer "the program" to repeated
  acronyms; avoid e.g. and i.e. ("for example", "that is") except in tight spaces.
- **Contractions**: common ones (you're, can't, don't, isn't, won't); not should've, shouldn't, couldn't, wouldn't,
  mustn't, it'll.
- **Words**: website, web page, web, email, online.
- **Links**: only links that serve the task; to the authoritative source; descriptive and unique, the same text for the
  same destination; "(PDF, 4.35 MB)", "(French only)", "(2:07 minutes)", combined "(French only, PDF, 0.46 MB)";
  intranet links marked "(accessible only on the Government of Canada network)".
- **Tables**: a title; headers on every row and column; the simplest structure; no blank cells ("Not applicable",
  "0", "no data").
- **Inclusive**: gender-inclusive writing by default; reflect Canada's diversity in images.
- Interface copy (GCDS): buttons a verb or verb + noun, literal, unique on the page; error messages say what's needed
  and how to fix it, blame-free, without "error", "invalid" or exclamation marks; labels short and specific; hints
  instructional.

## 7. Writing in French (Guide de rédaction)

French content follows the French guide, not a translation of the English rules. Where they differ:
- Lists: items that complete a lead-in start lowercase and end with a semicolon, the last with a period.
- Dates: « 31 juillet 2016 » (no comma, non-breaking space between day and month); numeric `aaaa-mm-jj` only where
  space is tight; ranges « du 29 mars au 4 avril »; fiscal years « 2024 à 2025 ».
- Times: « 16 h 30 », « de 9 h à 17 h ».
- Symbols: « 20 % », « 100 $ » (non-breaking space before); decimal comma (« 1,5 Mo »); ordinals « 1er », « 2e »;
  non-breaking space between a number and its word (« 5 millions »).
- Phone: « 613-999-9900 poste 123 ». Addresses, as in the guide: « 105-11 rue Laurier », « Gatineau QC  K1A 0S5 ».
- No exclamation or question mark after list items. For other typography (spacing around punctuation, quotation
  marks), follow the guide and the Translation Bureau's writing tools rather than European French habits.
- Same principles: plain language, « vous », sentence case for titles, no ending punctuation on titles, descriptive
  links (« (en anglais seulement) », « (PDF, 1,5 Mo) »), inclusive writing.
- GCDS terms: « Système de design GC », « date de modification », « avis » (notice), « Avis » (Terms and conditions),
  « Confidentialité » (Privacy).

## 8. URLs

Canada.ca domain (subdomains with approval, resolving without `www`). URLs in plain-language keywords, lowercase,
hyphens between words, unilingual in the page's language, US-ASCII only (« meteo », not « météo »), no superfluous
words, duplicate keywords or apostrophes; acronyms only when better known. Equivalent unilingual names per language
(youth.canada.ca / jeunesse.canada.ca) or one bilingual name with a language splash page.
