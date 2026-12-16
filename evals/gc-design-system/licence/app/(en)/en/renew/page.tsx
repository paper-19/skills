import type { Metadata } from 'next';
import {
  GcdsBreadcrumbs, GcdsBreadcrumbsItem, GcdsButton, GcdsCard, GcdsContainer, GcdsDateModified, GcdsFooter, GcdsHeader,
  GcdsHeading, GcdsSearch, GcdsText,
} from '@gcds-core/components-react';

export const metadata: Metadata = { title: 'Renew your boating licence - Canada.ca' };

export default function Page() {
  return (
    <>
      <GcdsHeader langHref="/fr/renouveler-permis" skipToHref="#main-content">
        <GcdsSearch slot="search" placeholder="Canada.ca" />
        <GcdsBreadcrumbs slot="breadcrumb">
          <GcdsBreadcrumbsItem href="/en/boating">Boating</GcdsBreadcrumbsItem>
        </GcdsBreadcrumbs>
      </GcdsHeader>
      <GcdsContainer id="main-content" layout="page" tag="main">
        <GcdsHeading tag="h1">Renew your boating licence</GcdsHeading>
        <GcdsText>Renew before March 31, 2027. The fee is $1,250.50 for commercial boats and $32.75 for all others.</GcdsText>
        <GcdsHeading tag="h2">What you need</GcdsHeading>
        <ul>
          <li>Your licence number</li>
          <li>A credit card</li>
        </ul>
        <GcdsButton type="link" buttonRole="start" href="/en/renew/start">Renew now</GcdsButton>
        <GcdsCard cardTitle="Lost your licence?" cardTitleTag="h3" href="/en/replace" description="Ask for a replacement." />
        <GcdsDateModified>2026-12-02</GcdsDateModified>
      </GcdsContainer>
      <GcdsFooter display="full" contextualHeading="Boating licences"
        contextualLinks={{ 'Contact us': '/en/contact', Fees: '/en/fees' }} />
    </>
  );
}
