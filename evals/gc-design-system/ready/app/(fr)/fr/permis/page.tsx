import type { Metadata } from 'next';
import {
  GcdsBreadcrumbs, GcdsBreadcrumbsItem, GcdsButton, GcdsCard, GcdsContainer, GcdsDateModified, GcdsDetails, GcdsFooter,
  GcdsGrid, GcdsHeader, GcdsHeading, GcdsNotice, GcdsSearch, GcdsText, GcdsTopicMenu,
} from '@gcds-core/components-react';

export const metadata: Metadata = {
  title: 'Permis de bateau - Canada.ca',
  description: 'Comment demander, renouveler ou remplacer un permis de bateau.',
};

export default function Page() {
  return (
    <>
      <GcdsHeader langHref="/en/licences" skipToHref="#main-content">
        <GcdsSearch slot="search" placeholder="Canada.ca" />
        <GcdsTopicMenu slot="menu" />
        <GcdsBreadcrumbs slot="breadcrumb">
          <GcdsBreadcrumbsItem href="/fr/navigation-plaisance">Navigation de plaisance</GcdsBreadcrumbsItem>
        </GcdsBreadcrumbs>
      </GcdsHeader>
      <GcdsContainer id="main-content" layout="page" tag="main">
        <GcdsHeading tag="h1">Permis de bateau</GcdsHeading>
        <GcdsNotice notice-role="info" notice-title="Délai de traitement" notice-title-tag="h2">
          <GcdsText>Nous traitons les demandes en 10 jours ouvrables.</GcdsText>
        </GcdsNotice>
        <GcdsHeading tag="h2">Demander un permis</GcdsHeading>
        <GcdsText>Vous avez besoin d&apos;une pièce d&apos;identité et d&apos;une carte de crédit.</GcdsText>
        <GcdsButton type="link" buttonRole="start" href="/fr/demande">Faire une demande</GcdsButton>
        <GcdsDetails detailsTitle="Permis perdu ou volé">
          <GcdsText>Vous pouvez demander un nouveau permis en ligne.</GcdsText>
        </GcdsDetails>
        <GcdsHeading tag="h2">Autres services</GcdsHeading>
        <GcdsGrid columns="1fr" columnsTablet="1fr 1fr">
          <GcdsCard cardTitle="Renouveler un permis" cardTitleTag="h3" href="/fr/renouveler"
            description="Renouvelez votre permis avant sa date d'expiration." />
          <GcdsCard cardTitle="Sécurité nautique" cardTitleTag="h3" href="/fr/securite"
            description="Suivez un cours avant de prendre le large." />
        </GcdsGrid>
        <GcdsDateModified>2026-12-04</GcdsDateModified>
      </GcdsContainer>
      <GcdsFooter display="full" contextualHeading="Permis de bateau"
        contextualLinks={{ 'Nous joindre': '/fr/contact', Frais: '/fr/frais' }} />
    </>
  );
}
