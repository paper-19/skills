# Forms: components, validation, errors

GCDS form components: `gcds-input`, `gcds-textarea`, `gcds-select`, `gcds-radios`, `gcds-checkboxes`,
`gcds-date-input`, `gcds-file-uploader`, grouped with `gcds-fieldset`, with `gcds-error-message` and
`gcds-error-summary`. Attributes: `gcds-lookup.mjs props <tag>`. Docs: each component page plus "Validate form
components" (https://design-system.canada.ca/en/components/validate-form-components/, French
https://design-system.canada.ca/fr/composants/valider-les-composants-de-formulaire/). Behaviour marked **not in
the docs** was read in the package source.

## Contents
1. Choosing a form component
2. How they work in a `<form>`
3. Validation
4. Error messages and the error summary
5. Content rules
6. Each component
7. A form from start to finish

## 1. Choosing a form component

| Asking for | Use |
| --- | --- |
| a short, single-line answer (name, email, phone, number, URL) | `gcds-input` with the right `type` |
| a long, free-form answer | `gcds-textarea` (optional character count with `maxlength`) |
| one answer from up to 7 options | `gcds-radios` |
| one answer from more than 7 options | `gcds-select` (ask other questions first to shorten the list) |
| any number of answers from a short list; one consent box | `gcds-checkboxes` (one option = a single checkbox) |
| a known date (birth, expiry, move) | `gcds-date-input` (`format` `full`, `compact` (month/year) or `iso`) |
| a year only or a day only / a month only | `gcds-input` / `gcds-select` |
| files | `gcds-file-uploader` (`accept`, `multiple`) |
| several related fields under one question | `gcds-fieldset` around them |

A date not yet known needs a date picker: GCDS has none. No component for a single label or hint: `gcds-label` and
`gcds-hint` are internal building blocks.

## 2. How they work in a `<form>`

`gcds-lookup.mjs check` flags the structural rules below (error summary, `gcds-input`, submit and reset buttons
inside a `<form>`; `novalidate` on a form with GCDS fields) in any file that holds whole forms.

- **Form-associated custom elements** (input, textarea, select, radios, checkboxes, date input, file uploader): the
  host element is the control. Values reach `FormData` and native submission under its `name` (checkboxes: one entry
  per checked value; date input: `YYYY-MM-DD` or `YYYY-MM`; file uploader: one file entry per file). Read the
  current value from the `value` **property** (input, textarea, select don't reflect it back to the attribute),
  `files` on the uploader, `event.detail`, or `new FormData(form)`.
- **Put `novalidate` on the `<form>`.** Otherwise the browser's own validation blocks submission before GCDS
  validates and before the error summary runs.
- **Submit**: each component listens for `submit` on its own `closest('form')`, validates (unless
  `validate-on="other"`) and cancels the submission while it has an error. Fields placed outside the form with
  `form="id"` are associated with it but don't validate or block on submit.
- **Submit and reset buttons**: `<gcds-button type="submit">` inside the form (light DOM). Enter in a `gcds-input`
  submits its form (**not in the docs:** and throws if the input isn't in a form).
- **Reset** (`<form>.reset()`, reset buttons) restores each component's initial value.
- **Not in the docs:** checkboxes add their values through a `formdata` listener on the whole document, which doesn't check
  which form is submitting: give checkbox groups names unique on the page.
- Methods on every form component: `validate()`, `checkValidity()` (native validity only, not custom validators),
  `getValidationMessage()`; property `validity`.
- `required` forces `disabled` off on input, textarea, select, file uploader and checkboxes. A disabled field clears
  its error.

## 3. Validation

- **Built in.** Fields validate on blur by default and again on submit. `required` adds the built-in required
  check; fields with format requirements (`type="email"`, `url`, `pattern`, `minlength`, `maxlength`, `min`, `max`,
  `step`) validate those even when optional.
- **`validate-on`**: `blur` (default; also on submit), `submit`, `other` (you call `el.validate()`; no validation or
  blocking on submit).
- **`validator`** is a property (no attribute), an array run in order; the first failure wins. Entries: built-in
  names (`'requiredField'`, `'requiredEmailField'`, `'requiredSelectField'`, `'requiredRadio'`,
  `'requiredCheckboxGroup'`, `'requiredCheckboxSingle'`, `'requiredDateInput'`, `'requiredFileInput'`) or objects:

  ```js
  const atLeastTwoWords = {
    validate: (value) => ({
      valid: !value || value.trim().split(/\s+/).length >= 2,
      reason: {en: 'Enter your first and last name.', fr: 'Saisissez votre prénom et votre nom.'},
    }),
  };
  // Keep the required check: assigning validator after load replaces the array that `required` filled.
  inputEl.validator = ['requiredField', atLeastTwoWords];
  ```
  A custom validator always supplies `reason.en` and `reason.fr`; the component shows the one for its language.
  Validators receive the value: a string, or `undefined`/`null` before anything is entered (input, textarea, select,
  radios); `string[]` for checkboxes; a `FileList` for the uploader; for the date input `"YYYY-MM-DD"` (`"YYYY-MM"`
  with `format="compact"`), built even when parts are empty.
- **Events**: `gcdsError` (detail `{message: "Label - reason"}`) and `gcdsValid` after each validation.
- **Server-side errors**: render `error-message="…"` on the field (it shows the error and sets `aria-invalid`
  without emitting `gcdsError`) and list it in the summary with `error-links`.
- **Not in the docs:** a format error on an optional field (bad email, too long, out of range) shows inline and blocks submit,
  but emits no `gcdsError`, so it's missing from a listening error summary. To list it, add a `validator` that
  checks the format and accepts an empty value.
- **Not in the docs:** when a field fails one check and then a different one, the error summary lists both until the
  field is valid. One validator that covers both cases avoids it.
- **Not in the docs:** with the default `validate-on="blur"`, pressing the submit button right after typing something wrong
  can do nothing: leaving the field shows its error, which pushes the button away before the mouse is released. If
  people say Send needs two clicks, set `validate-on="submit"` on the fields above it.

## 4. Error messages and the error summary

### gcds-error-message
The components render their own error message from `error-message` or validation. Use `gcds-error-message`
(`message-id` required; its id becomes `error-message-<message-id>`) only next to your own non-GCDS control, and
point that control's `aria-describedby` at the id.

### gcds-error-summary
The list of problems in a form, shown on submit when there are any, with links that move focus to each field.
- **Place it inside the same `<form>` as the fields, first in the form.** (**Not in the docs:** it only collects events and
  submits from fields whose `closest('form')` is its own; outside the form it never shows anything.)
- **`listen`** (default): collects `gcdsError`/`gcdsValid` from GCDS components; on submit, lists the errors in
  their on-screen order, then moves focus to itself. Items read "Label - message".
- **`error-links`**: your own errors, as JSON `'{"#field-id": "Enter your date of birth."}'` (href selector →
  text), in form order, the same words as the inline messages. The summary then shows **as soon as the page loads**
  (no submit needed, and focus doesn't move to it: put it where people will see it first). Setting it turns `listen`
  off: the two don't combine (the docs example uses both). The target is a host `id`, inside a form.
- `heading` makes the heading more specific ("There was a problem" by default); it's always an h2.
- Enable every control the person needs to fix the errors.

## 5. Content rules

- **Labels**: short, specific, unique on the page, sentence case, no jargon or idioms; a statement, not a question
  ("Your full name", "Manager's name"); explain unusual terms in brackets ("Handle (name you'd like to go by)").
  Always set a label (`label`, or `legend` for groups); hide it (`hide-label`, `hide-legend`) only where the purpose
  is obvious (search, chat, tables, settings), and then drop the hint.
- **Hints** (`hint`): instructional, brief, specific: format, constraints, "Select all that apply", "Select the
  response that best applies". Never in a placeholder: placeholders vanish and fail accessibility (`gcds-input` has
  no placeholder at all; `gcds-textarea` passes one through: don't use it in forms).
- **Options**: at most 7 for radios and checkboxes; short; logical order (alphabetical, or most to least common);
  offer "None of the above" when possible; never pre-select.
- **Size** inputs to the answer: `size` in characters for known lengths (6 for a postal code, 10 for a phone
  number); at most 75 characters; longer answers need a textarea. `inputmode="numeric"` with `type="text"` for
  numbers that aren't quantities (account numbers, codes).
- **Error messages** (`error-message` text and custom `reason`s): one reason; what's needed and how to fix it, in a
  line or two; blame-free ("Enter your date of birth", not "You didn't enter…"); no "error", "invalid", "mandatory",
  exclamation marks or capitals; same text inline and in the summary. Write one for every required field; avoid them
  on optional fields except for format.
- Built-in messages (EN/FR) already follow these rules: "Enter information to continue." / "Saisissez des
  renseignements pour continuer.", "Choose an option to continue.", "Enter a valid email address to continue. Use a
  standard format. Example: name@address.ca.", date input "Enter the day.", "Year must be 4 digits."…
- Only collect information you're authorized to handle, and protect it to Government of Canada standards.

## 6. Each component

- **gcds-input** (`input-id`, `label`, `name` required): `type` `text` (also for names, codes, non-quantity numbers,
  decimals), `email`, `tel`, `password` (constraints in the hint), `number` (whole quantities), `search`, `url`.
  `autocomplete` for personal data. `suggestions` (JSON options) for a datalist. **Not in the docs:** no `placeholder`.
- **gcds-textarea** (`textarea-id`, `label`, `name`): `maxlength` adds a "Characters left" counter with a hidden
  "You can enter up to N characters" (the docs write `max-length`; the attribute is `maxlength`). `rows`.
- **gcds-select** (`select-id`, `label`, `name`): options as `<option>` (and `<optgroup>`) children; there is no
  `options` attribute. `default-value="Select an option"` adds a disabled, empty-valued first option with that text,
  so nothing is pre-selected.
- **gcds-radios** (`name`, `legend`, `options` required): `options` JSON
  `'[{"id":"yes","label":"Yes","value":"yes"},{"id":"no","label":"No","value":"no"}]'` (`id`, `label`, `value`
  required; `hint`, `checked` optional). **Not in the docs:** at least two options or it doesn't render; any other key, or
  `checked` as anything but a JSON boolean (`"checked": true`), invalidates the options. Before 1.8.0 a preset or
  script-assigned value isn't submitted with the form.
- **gcds-checkboxes** (`name`, `options` required; `legend` for a group): `options` JSON with `id`, `label` required,
  `value`, `hint`, `checked` optional. **Not in the docs:** `checked` must be a JSON boolean (`"checked": true`, not
  `"true"`) or nothing renders; a missing `value` submits `on`; one option renders a single checkbox without a
  fieldset (use `hide-label` there, `hide-legend` for groups). Don't pre-check.
- **gcds-date-input** (`name`, `legend`, `format` required): `full` (month name, day, year; English order month day
  year, French day month year), `compact` (month and year), `iso` (numeric year, month, day). `min`/`max`. Hint: show
  the expected form ("For example, 7 9 2021"). **Not in the docs:** only `gcdsError`/`gcdsValid` come from the date input
  itself; the change, input, focus and blur events you see are its sub-fields'.
- **gcds-file-uploader** (`uploader-id`, `label`, `name`): `accept`, `multiple`; hint states types and maximum size.
  Selected files listed with Remove buttons. Read `files` (FileList) and `value` (names).
- **gcds-fieldset** (`legend`, `legend-size` `h2`–`h6` required): groups related fields under a question; the
  legend reads as the question, sentence case. `legend-size` only sizes the text; it stays a legend, not a heading.
  Don't wrap a single field. Radios, checkboxes and date input draw their own fieldset.

## 7. A form from start to finish

```html
<form novalidate action="/apply" method="post">
  <gcds-error-summary></gcds-error-summary>

  <gcds-input input-id="full-name" name="full-name" label="Full name" required autocomplete="name"></gcds-input>
  <gcds-input input-id="email" name="email" type="email" label="Email address"
    hint="We'll only use it to reply to you." required autocomplete="email"></gcds-input>
  <gcds-radios name="contact" legend="How should we contact you?" required
    options='[{"id":"contact-email","label":"Email","value":"email"},{"id":"contact-phone","label":"Phone","value":"phone"}]'></gcds-radios>

  <gcds-button type="submit">Send</gcds-button>
</form>
```

- Attributes as written: strings, JSON strings for objects and arrays, booleans present or left out. A boolean whose
  default is `true` is turned off with the attribute `"false"` (`character-limit="false"`); one whose default is
  `false` is simply left out.
- Events and properties from a script, once the element is defined:
  ```js
  await customElements.whenDefined('gcds-input');
  const name = document.querySelector('gcds-input[name="full-name"]');
  name.addEventListener('gcdsChange', (event) => console.log(event.detail));
  name.validator = ['requiredField', atLeastTwoWords]; // a property, not an attribute (§3)
  document.querySelector('form').addEventListener('submit', (event) => {
    const data = new FormData(event.target); // the components' values, under their names
  });
  ```
- Somewhere to post: the form's `action` must reach a service authorized to receive what it collects.
