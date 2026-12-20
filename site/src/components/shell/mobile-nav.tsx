"use client"

import { useState } from "react"
import { Menu } from "lucide-react"
import type { NavSection } from "@docframes/content"
import { Dialog, DialogContent, DialogTitle, DialogTrigger } from "@docframes/ui/components/dialog"
import { SidebarNav } from "./sidebar"

export function MobileNav({ nav }: { nav: NavSection[] }) {
  const [open, setOpen] = useState(false)
  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger className="shell-icon-btn lg:hidden" aria-label="Menu">
        <Menu size={18} />
      </DialogTrigger>
      <DialogContent className="top-0 left-0 h-full max-w-[300px] translate-x-0 rounded-none border-y-0 border-l-0 p-4">
        <DialogTitle className="sr-only">Menu</DialogTitle>
        <div className="h-full overflow-y-auto">
          <SidebarNav nav={nav} onNavigate={() => setOpen(false)} />
        </div>
      </DialogContent>
    </Dialog>
  )
}
