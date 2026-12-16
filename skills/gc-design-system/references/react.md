# React and Next.js

For projects that use `@gcds-core/components-react`: `<GcdsNotice>`, `<GcdsInput>` and so on. Every component's rules are
in the other references; this file covers what differs in React. Behaviour here isn't in the docs: it was seen in a
browser with Next.js 16 (App Router, development and production) and React 19.

## Contents
1. Setup and names
2. Server rendering: the notice and forms
3. Forms
4. Tables with custom cells
5. Links and language

## 1. Setup and names

```sh
npm install @gcds-core/components @gcds-core/components-react
```
Import the styles once, in the root layout: `import '@gcds-core/components-react/gcds.css';`. Importing a component
registers it: don't also load `gcds.esm.js` or call `defineCustomElements()`.

- **Props are camelCase** (`noticeTitleTag`, `langHref`), and arrays and objects are passed as they are, not as JSON
  strings: `options={[{id: 'yes', label: 'Yes', value: 'yes'}, …]}`, `contextualLinks={{'Contact us': '/contact'}}`.
  `gcds-lookup.mjs props GcdsInput` lists props and events under their React names.
- **Events** are `onGcds…` props with the value in `event.detail`: `onGcdsInput={(e) => setName(e.detail)}`.
- **`validator` is a prop**: `validator={['requiredField', twoWords]}` (`forms.md` §3 for its shape).
- The package is marked `'use client'`, so a server component can render its components. Passing a function (`onGcds…`,
  a custom `validator`, `renderCell`) needs a client component, as anywhere in React.

## 2. Server rendering: the notice and forms

The React package leaves camelCase props out of the server's HTML: the page arrives with an empty `<gcds-notice>`, the
element starts without its props, and React sets them a moment later. Most components catch up, after logging "Render
error, please check required properties" once: that message on first load is expected. Two things may not catch up. It
depends on load order: they tend to fail on a first visit and work on a reload or after a client-side navigation, so
test with an empty cache:

- **`GcdsNotice` can stay empty.** Write its props as attributes, which do reach the server's HTML:
  ```tsx
  <GcdsNotice notice-role="warning" notice-title="Renew by March 31" notice-title-tag="h2">
  ```
  TypeScript doesn't check hyphenated names; `gcds-lookup.mjs check` does.
- **`required` can do nothing**: an empty field submits with no error. Render forms only in
  the browser. Nothing is lost, as the server's HTML for a field is empty anyway:
  ```tsx
  'use client';
  import dynamic from 'next/dynamic';
  const ApplyForm = dynamic(() => import('./apply-form'), {ssr: false});
  ```

## 3. Forms

Everything in `forms.md` applies, with `noValidate` on the `<form>`. Two more things go wrong in React:

- **`GcdsInput`, `GcdsTextarea` and `GcdsFileUploader` are missing from `FormData`.** The package sets `name` as a
  property, and the browser needs the attribute. Set it with a `ref`, or keep the value in state from `onGcdsInput`.
- **`onSubmit` and `<form action={fn}>` run before GCDS validates**, so they run with errors on the page, and
  `event.defaultPrevented` is still false. Validate first, then send. A server action validates again on the server.

```tsx
'use client';
import type {FormEvent} from 'react';
import {GcdsButton, GcdsErrorSummary, GcdsInput} from '@gcds-core/components-react';

type Field = HTMLElement & {validate(): Promise<void>; errorMessage?: string};
const FIELDS = 'gcds-input, gcds-textarea, gcds-select, gcds-radios, gcds-checkboxes, gcds-date-input, gcds-file-uploader';
const named = (name: string) => (el: HTMLElement | null) => el?.setAttribute('name', name);

export default function ApplyForm() {
  async function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget; // null after the first await
    const fields = [...form.querySelectorAll<Field>(FIELDS)];
    await Promise.all(fields.map((field) => field.validate()));
    if (fields.some((field) => field.errorMessage)) return; // the error summary lists them
    await fetch('/api/apply', {method: 'POST', body: new FormData(form)});
  }
  return (
    <form noValidate onSubmit={onSubmit}>
      <GcdsErrorSummary />
      <GcdsInput ref={named('full-name')} inputId="full-name" name="full-name" label="Full name" required />
      <GcdsButton type="submit">Send</GcdsButton>
    </form>
  );
}
```

## 4. Tables with custom cells

A column takes `renderCell` (`({value, row, rowIndex, column}) => …`) instead of the HTML version's `<template>`. The
cells show only when **both** hold:
- the column also has `slotted: true`;
- the rows have no `id` key: name it something else (`ref`, `caseId`).

`renderCell` also runs on the server, so it can't use `window`.

## 5. Links and language

- `GcdsLink` and links in GCDS navigation load the whole page. To navigate in the browser:
  `onGcdsClick={(e) => { e.preventDefault(); router.push(e.detail); }}` (the detail is the `href`).
- Set `<html lang>` on the server for each language's pages. Components read it once, so let the header's language
  toggle load the page, as it does by default.
