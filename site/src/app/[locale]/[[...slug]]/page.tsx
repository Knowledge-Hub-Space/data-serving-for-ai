import type { Metadata } from "next"
import { notFound } from "next/navigation"
import { renderMdx, type NavSection } from "@docframes/content"
import { mdxComponents } from "@/components/mdx"
import { PageFooter } from "@/components/shell/page-footer"
import { TopicPath } from "@/components/shell/topic-path"
import { Toc } from "@/components/shell/toc"
import { content, LOCALES, toLocale } from "@/lib/site"

type Params = Promise<{ locale: string; slug?: string[] }>

export async function generateStaticParams() {
  const all = await Promise.all(
    LOCALES.map(async (locale) => (await content.getPages(locale)).map((p) => ({ locale, slug: p.slug ? p.slug.split("/") : [] }))),
  )
  return all.flat()
}

export async function generateMetadata({ params }: { params: Params }): Promise<Metadata> {
  const { locale, slug } = await params
  const page = await content.getPage(toLocale(locale), (slug ?? []).join("/"))
  return page ? { title: page.frontmatter.title, description: page.frontmatter.description } : {}
}

export default async function DocPage({ params }: { params: Params }) {
  const { locale: raw, slug: parts } = await params
  const locale = toLocale(raw)
  const slug = (parts ?? []).join("/")
  const page = await content.getPage(locale, slug)
  if (!page) notFound()

  const [nav, neighbours, links, stops, body] = await Promise.all([
    content.getNav(locale),
    content.getNeighbours(locale, slug),
    content.getRelated(locale, slug),
    content.getTopic(locale, slug),
    renderMdx(page.body, mdxComponents),
  ])
  const section = nav.find((s: NavSection) => s.id === page.frontmatter.section)

  return (
    <div className="shell-page">
      <main id="main" className="shell-article">
        <header className="shell-article__head">
          {stops.length ? <TopicPath locale={locale} stops={stops} /> : null}
          {section ? <p className="shell-article__section">{section.title}</p> : null}
          <h1 className="shell-article__title">{page.frontmatter.title}</h1>
          {page.frontmatter.description ? <p className="shell-article__lead">{page.frontmatter.description}</p> : null}
          {page.fallback ? (
            <p className="shell-article__fallback">
              {locale === "en" ? "This page is not translated yet; showing the Vietnamese version." : ""}
            </p>
          ) : null}
        </header>
        <article className="docframes-prose">{body}</article>
        <PageFooter
          slug={slug}
          prev={neighbours.prev}
          next={neighbours.next}
          related={links.related}
          prerequisites={links.prerequisites}
        />
      </main>
      <Toc headings={page.headings} />
    </div>
  )
}
