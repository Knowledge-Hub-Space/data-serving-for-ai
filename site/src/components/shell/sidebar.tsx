"use client"

import Link from "next/link"
import { usePathname } from "next/navigation"
import { Check } from "lucide-react"
import type { NavSection } from "@docframes/content"
import { useT } from "@docframes/i18n/react"
import { useProgress } from "@docframes/flow/progress"

export function SidebarNav({ nav, onNavigate }: { nav: NavSection[]; onNavigate?: () => void }) {
  const { locale, m } = useT()
  const pathname = usePathname()
  const progress = useProgress()
  const all = nav.flatMap((s) => s.pages)
  const read = all.filter((p) => progress.pages[p.slug]).length

  return (
    <nav className="shell-nav" aria-label="Docs">
      <div className="shell-nav__progress">
        <span>{m("progress")}</span>
        <span className="tabular-nums">
          {read}/{all.length}
        </span>
        <span className="shell-nav__meter" aria-hidden>
          <span style={{ transform: `scaleX(${all.length ? read / all.length : 0})` }} />
        </span>
      </div>
      {nav.map((section) => (
        <div key={section.id} className="shell-nav__section">
          <p className="shell-nav__heading">{section.title}</p>
          <ul>
            {section.pages.map((page) => {
              const target = page.slug ? `/${locale}/${page.slug}` : `/${locale}`
              const active = pathname === target
              const done = Boolean(progress.pages[page.slug])
              return (
                <li key={page.slug}>
                  <Link
                    href={target}
                    aria-current={active ? "page" : undefined}
                    className="shell-nav__link"
                    onClick={onNavigate}
                  >
                    <span className="flex-1">{page.title}</span>
                    {done ? <Check size={13} className="shell-nav__done" aria-label={m("completed")} /> : null}
                  </Link>
                </li>
              )
            })}
          </ul>
        </div>
      ))}
    </nav>
  )
}
