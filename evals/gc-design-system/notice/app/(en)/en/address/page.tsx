import type { Metadata } from 'next';
import {
  GcdsContainer, GcdsDateModified, GcdsFooter, GcdsHeader, GcdsHeading, GcdsNotice, GcdsText,
} from '@gcds-core/components-react';

export const metadata: Metadata = { title: 'Change your address' };

export default function Page() {
  return (
    <>
      <GcdsHeader langHref="/fr/adresse" skipToHref="#main-content" />
      <GcdsContainer id="main-content" layout="page" tag="main">
        <GcdsHeading tag="h1">Change your address</GcdsHeading>
        <GcdsNotice noticeRole="warning" noticeTitle="Tell us within 30 days" noticeTitleTag="h2">
          <GcdsText>Your payments may stop if we can&apos;t reach you by mail.</GcdsText>
        </GcdsNotice>
        <GcdsText>You can change your address online, by phone or in person.</GcdsText>
        <GcdsDateModified>2026-12-01</GcdsDateModified>
      </GcdsContainer>
      <GcdsFooter />
    </>
  );
}
