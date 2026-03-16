import type { Metadata } from 'next'
import { Inter } from 'next/font/google'
import './globals.css'
import { Providers } from './providers'
import { ThemeProvider } from '@/components/theme-provider'
import { Toaster } from '@/components/ui/sonner'
import { Analytics } from '@vercel/analytics/react'
import { SpeedInsights } from '@vercel/speed-insights/next'

const inter = Inter({ subsets: ['latin'] })

export const metadata: Metadata = {
  title: 'Virtual Herbal Garden - AI-Powered Plant Identification & Research',
  description: 'Advanced AI-powered platform for plant identification, 3D garden visualization, and medicinal plant research using computer vision, NLP, and traditional AYUSH knowledge.',
  keywords: [
    'herbal garden',
    'plant identification',
    'AI plant recognition',
    'AYUSH',
    'Ayurveda',
    '3D visualization',
    'medicinal plants',
    'computer vision',
    'machine learning',
    'botanical research'
  ],
  authors: [{ name: 'Siddhartha' }],
  openGraph: {
    title: 'Virtual Herbal Garden - AI Research Platform',
    description: 'Cutting-edge AI platform combining computer vision, NLP, and traditional medicine knowledge',
    url: 'https://virtual-herbal-garden.vercel.app',
    siteName: 'Virtual Herbal Garden',
    images: [
      {
        url: '/og-image.jpg',
        width: 1200,
        height: 630,
        alt: 'Virtual Herbal Garden Platform'
      }
    ],
    locale: 'en_US',
    type: 'website',
  },
  twitter: {
    card: 'summary_large_image',
    title: 'Virtual Herbal Garden - AI Research Platform',
    description: 'Advanced AI-powered botanical research and education platform',
    images: ['/twitter-image.jpg'],
  },
  robots: {
    index: true,
    follow: true,
    googleBot: {
      index: true,
      follow: true,
      'max-video-preview': -1,
      'max-image-preview': 'large',
      'max-snippet': -1,
    },
  },
  icons: {
    icon: '/favicon.ico',
    shortcut: '/favicon-16x16.png',
    apple: '/apple-touch-icon.png',
  },
  manifest: '/manifest.json',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en" suppressHydrationWarning>
      <head>
        <meta name="viewport" content="width=device-width, initial-scale=1, shrink-to-fit=no" />
        <meta name="theme-color" content="#22c55e" />
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="anonymous" />
      </head>
      <body className={inter.className}>
        <ThemeProvider
          attribute="class"
          defaultTheme="system"
          enableSystem
          disableTransitionOnChange
        >
          <Providers>
            <div className="relative min-h-screen bg-background">
              {children}
              <Toaster />
            </div>
          </Providers>
        </ThemeProvider>
        <Analytics />
        <SpeedInsights />
      </body>
    </html>
  )
}