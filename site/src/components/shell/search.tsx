"use client"

import { useEffect, useState } from "react"
import { useRouter } from "next/navigation"
import { FileText, Hash, Search } from "lucide-react"
import type { SearchEntry } from "@docframes/content"
import { useT } from "@docframes/i18n/react"
import { Command, CommandEmpty, CommandGroup, CommandInput, CommandItem, CommandList } from "@docframes/ui/components/command"
import { Dialog, DialogContent, DialogTitle } from "@docframes/ui/components/dialog"
import { Kbd } from "@docframes/ui/components/kbd"

/** ⌘K / Ctrl+K search over page titles, descriptions and headings. */
export function SearchDialog({ index }: { index: SearchEntry[] }) {
  const { locale, m } = useT()
  const router = useRouter()
  const [open, setOpen] = useState(false)

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
        e.preventDefault()
        setOpen((o) => !o)
      }
    }
    window.addEventListener("keydown", onKey)
    return () => window.removeEventListener("keydown", onKey)
  }, [])

  const go = (path: string) => {
    setOpen(false)
    router.push(path)
  }
  const pageHref = (slug: string) => (slug ? `/${locale}/${slug}` : `/${locale}`)

  return (
    <>
      <button type="button" className="shell-search" onClick={() => setOpen(true)}>
        <Search size={14} aria-hidden />
        <span className="hidden sm:inline">{m("search")}</span>
        <Kbd className="hidden sm:inline-flex">⌘K</Kbd>
      </button>
      <Dialog open={open} onOpenChange={setOpen}>
        <DialogContent>
          <DialogTitle className="sr-only">{m("search")}</DialogTitle>
          <Command loop>
            <CommandInput placeholder={m("searchPlaceholder")} />
            <CommandList>
              <CommandEmpty>{m("noResults")}</CommandEmpty>
              {index.map((entry) => (
                <CommandGroup key={entry.slug} heading={entry.section}>
                  <CommandItem
                    value={`${entry.title} ${entry.description ?? ""} ${entry.slug}`}
                    onSelect={() => go(pageHref(entry.slug))}
                  >
                    <FileText size={14} className="text-subtle" aria-hidden />
                    <span>{entry.title}</span>
                  </CommandItem>
                  {entry.headings.map((h) => (
                    <CommandItem
                      key={h.id}
                      value={`${entry.title} ${h.text}`}
                      onSelect={() => go(`${pageHref(entry.slug)}#${h.id}`)}
                    >
                      <Hash size={14} className="text-subtle" aria-hidden />
                      <span className="text-muted-foreground">{entry.title} ›</span>
                      <span>{h.text}</span>
                    </CommandItem>
                  ))}
                </CommandGroup>
              ))}
            </CommandList>
          </Command>
        </DialogContent>
      </Dialog>
    </>
  )
}
