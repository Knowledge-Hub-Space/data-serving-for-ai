"use client"

import { useEffect, useRef } from "react"
import Link from "next/link"
import { ArrowLeft, ArrowRight } from "lucide-react"
import { useT } from "@docframes/i18n/react"
import { markPageRead } from "@docframes/flow/progress"

type PageLink = { slug: string; title: string; description?: string }

/**
 * End of an article: prerequisites, related topics, prev/next.
 * Reaching it marks the page as read (sidebar progress).
 */
export function PageFooter({
  slug,
  prev,
  next,
  related,
  prerequisites,
}: {
  slug: string
  prev?: PageLink
  next?: PageLink
  related: PageLink[]
  prerequisites: PageLink[]
}) {
  const { locale, m } = useT()
  const ref = useRef<HTMLElement>(null)
  const link = (s: string) => (s ? `/${locale}/${s}` : `/${locale}`)

  useEffect(() => {
    const el = ref.current
    if (!el) return
    const observer = new IntersectionObserver(([entry]) => {
      if (entry?.isIntersecting) {
        markPageRead(slug)
        observer.disconnect()
      }
    })
    observer.observe(el)
    return () => observer.disconnect()
  }, [slug])

  return (
    <footer ref={ref} className="shell-footer">
      {prerequisites.length || related.length ? (
        <div className="shell-footer__topics">
          {prerequisites.length ? <TopicList title={m("prerequisites")} items={prerequisites} link={link} /> : null}
          {related.length ? <TopicList title={m("related")} items={related} link={link} /> : null}
        </div>
      ) : null}
      <div className="shell-footer__pager">
        {prev ? (
          <Link href={link(prev.slug)} className="shell-pager" data-dir="prev">
            <span className="shell-pager__label">
              <ArrowLeft size={13} aria-hidden /> {m("back")}
            </span>
            <span className="shell-pager__title">{prev.title}</span>
          </Link>
        ) : (
          <span />
        )}
        {next ? (
          <Link href={link(next.slug)} className="shell-pager" data-dir="next">
            <span className="shell-pager__label">
              {m("next")} <ArrowRight size={13} aria-hidden />
            </span>
            <span className="shell-pager__title">{next.title}</span>
          </Link>
        ) : null}
      </div>
    </footer>
  )
}

function TopicList({ title, items, link }: { title: string; items: PageLink[]; link: (s: string) => string }) {
  return (
    <div>
      <p className="shell-footer__heading">{title}</p>
      <ul className="shell-footer__list">
        {items.map((item) => (
          <li key={item.slug}>
            <Link href={link(item.slug)}>{item.title}</Link>
            {item.description ? <span>{item.description}</span> : null}
          </li>
        ))}
      </ul>
    </div>
  )
}
