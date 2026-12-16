'use client';
import dynamic from 'next/dynamic';
import { GcdsContainer, GcdsDateModified, GcdsFooter, GcdsHeader, GcdsHeading } from '@gcds-core/components-react';

// Forms render in the browser only
const FeedbackForm = dynamic(() => import('./feedback-form'), { ssr: false });

export default function Page() {
  return (
    <>
      <GcdsHeader langHref="/fr/retroaction" skipToHref="#main-content" />
      <GcdsContainer id="main-content" layout="page" tag="main">
        <GcdsHeading tag="h1">Send feedback</GcdsHeading>
        <FeedbackForm />
        <GcdsDateModified>2026-11-18</GcdsDateModified>
      </GcdsContainer>
      <GcdsFooter />
    </>
  );
}
