import Link from "next/link"
import type { TopicStop } from "@docframes/content"
import { message, type Locale } from "@docframes/i18n"

/** Where this page sits on its topic's learning path: what → problem → system → data → example → versions. */
export function TopicPath({ locale, stops }: { locale: Locale; stops: TopicStop[] }) {
  return (
    <nav className="shell-path" aria-label={message(locale, "learningPath")}>
      <ol>
        {stops.map((stop, i) => (
          <li key={stop.slug}>
            <Link href={`/${locale}/${stop.slug}`} aria-current={stop.current ? "page" : undefined} title={stop.title}>
              <span>{i + 1}</span> {stop.label}
            </Link>
          </li>
        ))}
      </ol>
    </nav>
  )
}
