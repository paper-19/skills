'use client';
import {
  GcdsCard, GcdsContainer, GcdsDateModified, GcdsFooter, GcdsHeader, GcdsHeading, GcdsTable,
} from '@gcds-core/components-react';

const payments = [
  { id: 'P-31', month: 'October 2026', status: 'Paid' },
  { id: 'P-32', month: 'November 2026', status: 'Paid' },
  { id: 'P-33', month: 'December 2026', status: 'Pending' },
];

export default function Page() {
  return (
    <>
      <GcdsHeader langHref="/fr/prestations" skipToHref="#main-content" />
      <GcdsContainer id="main-content" layout="page" tag="main">
        <GcdsHeading tag="h1">Your benefits</GcdsHeading>
        <GcdsTable
          columns={[
            { field: 'month', header: 'Month', rowHeader: true },
            { field: 'status', header: 'Status', renderCell: ({ value }) => <strong>{String(value)}</strong> },
          ]}
          data={payments}
        >
          <span slot="caption">Payments</span>
        </GcdsTable>
        <GcdsHeading tag="h2">Manage your payments</GcdsHeading>
        <GcdsCard cardTitle="Direct deposit" cardTitleTag="h3" href="/en/deposit" badge="New for December 2026"
          description="Change the bank account we pay into." />
        <GcdsDateModified>2026-12-01</GcdsDateModified>
      </GcdsContainer>
      <GcdsFooter contextualLinks={{ 'Contact us': '/en/contact', 'Service standards': '/en/standards' }} />
    </>
  );
}
