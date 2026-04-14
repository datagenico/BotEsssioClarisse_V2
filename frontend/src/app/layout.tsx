import type { Metadata } from 'next'
import './globals.css'

export const metadata: Metadata = {
  title: 'Portal IA - Esssio & Clarissse',
  description: 'Elige tu agente IA favorito',
  icons: {
    icon: '/favicon.svg',
  },
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="es" suppressHydrationWarning>
      <body suppressHydrationWarning>{children}</body>
    </html>
  )
}
