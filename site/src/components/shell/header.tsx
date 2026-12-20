"use client"

import Link from "next/link"
import { usePathname } from "next/navigation"
import { LOCALES, type Locale } from "@docframes/i18n"
import { useT } from "@docframes/i18n/react"
import type { NavSection, SearchEntry } from "@docframes/content"
import { ThemeToggle } from "./theme"
import { SearchDialog } from "./search"
import { MobileNav } from "./mobile-nav"

export function SiteHeader({
  title,
  nav,
  searchIndex,
}: {
  title: string
  nav: NavSection[]
  searchIndex: SearchEntry[]
}) {
  const { locale } = useT()
  return (
    <header className="shell-header">
      <div className="shell-header__inner">
        <MobileNav nav={nav} />
        <Link href={`/${locale}`} className="shell-brand">
          <span className="shell-brand__mark" aria-hidden />
          {title}
        </Link>
        <div className="ml-auto flex items-center gap-1">
          <SearchDialog index={searchIndex} />
          <LocaleSwitch />
          <ThemeToggle />
        </div>
      </div>
    </header>
  )
}

function LocaleSwitch() {
  const { locale, m } = useT()
  const pathname = usePathname()
  const swap = (target: Locale) => pathname.replace(/^\/(vi|en)(?=\/|$)/, `/${target}`)
  return (
    <div className="docframes-segment" role="group" aria-label={m("language")}>
      {LOCALES.map((l) => (
        <Link key={l} href={swap(l)} aria-pressed={l === locale} hrefLang={l} prefetch={false}>
          {l.toUpperCase()}
        </Link>
      ))}
    </div>
  )
}
