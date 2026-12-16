'use client';
import { useState, type FormEvent } from 'react';
import { GcdsButton, GcdsErrorSummary, GcdsInput, GcdsRadios, GcdsTextarea } from '@gcds-core/components-react';

export default function FeedbackForm() {
  const [sent, setSent] = useState(false);

  async function onSubmit(event: FormEvent<HTMLFormElement>) {
    if (event.defaultPrevented) return; // GCDS found errors
    event.preventDefault();
    await fetch('/api/feedback', { method: 'POST', body: new FormData(event.currentTarget) });
    setSent(true);
  }

  if (sent) return <p>Thank you.</p>;
  return (
    <form noValidate onSubmit={onSubmit}>
      <GcdsErrorSummary />
      <GcdsInput inputId="full-name" name="full-name" label="Full name" required autocomplete="name" />
      <GcdsRadios name="topic" legend="Topic" required
        options={[{ id: 'website', label: 'Website', value: 'website' }, { id: 'service', label: 'Service', value: 'service' }]} />
      <GcdsTextarea textareaId="comments" name="comments" label="Your comments" required />
      <GcdsButton type="submit">Send</GcdsButton>
    </form>
  );
}
