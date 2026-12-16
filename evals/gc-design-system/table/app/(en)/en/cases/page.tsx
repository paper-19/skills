import type { Metadata } from 'next';
import {
  GcdsContainer, GcdsDateModified, GcdsFooter, GcdsHeader, GcdsHeading, GcdsTable,
} from '@gcds-core/components-react';

export const metadata: Metadata = { title: 'Open cases' };

const cases = [
  { 'case-id': 'C-204', officer: 'Tremblay', 'date-opened': '2026-11-03' },
  { 'case-id': 'C-198', officer: 'Singh', 'date-opened': '2026-10-21' },
  { 'case-id': 'C-221', officer: 'Abbott', 'date-opened': '2026-11-27' },
];

export default function Page() {
  return (
    <>
      <GcdsHeader langHref="/fr/dossiers" skipToHref="#main-content" />
      <GcdsContainer id="main-content" layout="page" tag="main">
        <GcdsHeading tag="h1">Open cases</GcdsHeading>
        <GcdsTable
          sort
          columns={[
            { field: 'case-id', header: 'Case', rowHeader: true, sort: true },
            { field: 'officer', header: 'Officer', sort: true },
            { field: 'date-opened', header: 'Date opened', sort: true },
          ]}
          data={cases}
        >
          <span slot="caption">Open cases by officer</span>
        </GcdsTable>
        <GcdsDateModified>2026-12-01</GcdsDateModified>
      </GcdsContainer>
      <GcdsFooter />
    </>
  );
}
