import type { ReactNode } from "react"
import type { Metadata } from "next"
import { Inter, JetBrains_Mono } from "next/font/google"
import { SiteHeader } from "@/components/shell/header"
import { SidebarNav } from "@/components/shell/sidebar"
import { Providers } from "@/components/shell/providers"
import { themeScript } from "@/components/shell/theme"
import { content, LOCALES, toLocale } from "@/lib/site"
import "../globals.css"
import "@/components/shell/shell.css"

const inter = Inter({ subsets: ["latin", "vietnamese"], variable: "--font-inter", display: "swap" })
const mono = JetBrains_Mono({ subsets: ["latin", "vietnamese"], variable: "--font-jetbrains", display: "swap" })

export function generateStaticParams() {
  return LOCALES.map((locale) => ({ locale }))
}

export async function generateMetadata({ params }: { params: Promise<{ locale: string }> }): Promise<Metadata> {
  const { title } = await content.getMeta(toLocale((await params).locale))
  return { title: { default: title, template: `%s · ${title}` } }
}

export default async function LocaleLayout({
  children,
  params,
}: {
  children: ReactNode
  params: Promise<{ locale: string }>
}) {
  const locale = toLocale((await params).locale)
  const [nav, searchIndex, meta] = await Promise.all([
    content.getNav(locale),
    content.getSearchIndex(locale),
    content.getMeta(locale),
  ])

  return (
    <html lang={locale} className={`${inter.variable} ${mono.variable}`} suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: themeScript }} />
      </head>
      <body className="font-sans">
        <Providers locale={locale}>
          <a href="#main" className="sr-only focus:not-sr-only focus:fixed focus:top-2 focus:left-2 focus:z-50">
            Skip to content
          </a>
          <SiteHeader title={meta.title} nav={nav} searchIndex={searchIndex} />
          <div className="shell-body">
            <aside className="shell-sidebar">
              <SidebarNav nav={nav} />
            </aside>
            {children}
          </div>
        </Providers>
      </body>
    </html>
  )
}
