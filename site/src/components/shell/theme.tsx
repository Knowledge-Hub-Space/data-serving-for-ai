"use client"

import { useEffect, useState } from "react"
import { Moon, Sun } from "lucide-react"
import { useT } from "@docframes/i18n/react"

const KEY = "docframes-theme"

/** Inline in <head>: applies the theme before paint so there is no flash. */
export const themeScript = `(function(){try{var t=localStorage.getItem("${KEY}");var d=t?t==="dark":matchMedia("(prefers-color-scheme: dark)").matches;document.documentElement.classList.toggle("dark",d)}catch(e){}})()`

export function ThemeToggle() {
  const { m } = useT()
  const [dark, setDark] = useState<boolean | null>(null)

  useEffect(() => {
    setDark(document.documentElement.classList.contains("dark"))
  }, [])

  const toggle = () => {
    const next = !document.documentElement.classList.contains("dark")
    document.documentElement.classList.toggle("dark", next)
    try {
      localStorage.setItem(KEY, next ? "dark" : "light")
    } catch {
      /* ignore */
    }
    setDark(next)
  }

  return (
    <button type="button" onClick={toggle} className="shell-icon-btn" aria-label={m("theme")} title={m("theme")}>
      {dark ? <Sun size={16} /> : <Moon size={16} />}
    </button>
  )
}
