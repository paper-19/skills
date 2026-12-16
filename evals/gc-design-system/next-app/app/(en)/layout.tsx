import type { ReactNode } from 'react';
import '@gcds-core/components-react/gcds.css';

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en" dir="ltr">
      <body>{children}</body>
    </html>
  );
}
