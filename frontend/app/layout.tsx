import './globals.css'
import type { Metadata } from 'next'

export const metadata: Metadata = {
  title: 'Legal Document Templater',
  description: 'Transform legal documents into reusable templates',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  )
}

