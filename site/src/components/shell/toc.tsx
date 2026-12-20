"use client"

import { useEffect, useState } from "react"
import type { Heading } from "@docframes/content"
import { useT } from "@docframes/i18n/react"

/** Right-rail table of contents with scroll spy. */
export function Toc({ headings }: { headings: Heading[] }) {
  const { m } = useT()
  const [active, setActive] = useState<string | null>(null)

  useEffect(() => {
    const elements = headings.map((h) => document.getElementById(h.id)).filter((el): el is HTMLElement => Boolean(el))
    if (!elements.length) return
    const observer = new IntersectionObserver(
      (entries) => {
        const visible = entries.filter((e) => e.isIntersecting).sort((a, b) => a.boundingClientRect.top - b.boundingClientRect.top)
        if (visible[0]) setActive(visible[0].target.id)
      },
      { rootMargin: "-72px 0px -65% 0px" },
    )
    elements.forEach((el) => observer.observe(el))
    return () => observer.disconnect()
  }, [headings])

  if (!headings.length) return null
  return (
    <nav className="shell-toc" aria-label={m("onThisPage")}>
      <p className="shell-toc__title">{m("onThisPage")}</p>
      <ul>
        {headings.map((h) => (
          <li key={h.id} data-depth={h.depth}>
            <a href={`#${h.id}`} aria-current={active === h.id ? "location" : undefined}>
              {h.text}
            </a>
          </li>
        ))}
      </ul>
    </nav>
  )
}
