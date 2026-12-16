'use client';
import type { FormEvent } from 'react';
import { GcdsButton, GcdsErrorSummary, GcdsInput, GcdsTextarea } from '@gcds-core/components-react';

type Field = HTMLElement & { validate(): Promise<void>; errorMessage?: string };
const named = (name: string) => (el: HTMLElement | null) => el?.setAttribute('name', name);

export default function SubscribeForm() {
  async function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const fields = [...form.querySelectorAll<Field>('gcds-input, gcds-textarea')];
    await Promise.all(fields.map((field) => field.validate()));
    if (fields.some((field) => field.errorMessage)) return;
    await fetch('/api/comments', { method: 'POST', body: new FormData(form) });
  }

  return (
    <form noValidate onSubmit={onSubmit}>
      <GcdsErrorSummary />
      <GcdsTextarea ref={named('comments')} textareaId="comments" name="comments" label="Your comments" required />
      <GcdsInput ref={named('email')} inputId="email" name="email" type="email" label="Email address (optional)"
        hint="Only if you want a reply." />
      <GcdsButton type="submit">Send</GcdsButton>
    </form>
  );
}
