import { useState } from 'react'
import { Menu, X } from 'lucide-react'
import PillButton from './PillButton'

const navLinks = [
  { label: 'Le projet', href: '#contexte' },
  { label: 'La solution', href: '#solution' },
  { label: 'Le diagnostic', href: '#parcours' },
  { label: 'Le prototype', href: '#fonctionnalites' },
]

export default function Header() {
  const [menuOpen, setMenuOpen] = useState(false)

  return (
    <header className="sticky top-0 z-40 border-b border-border bg-background">
      <div className="section-container">
        <div className="flex h-[4.5rem] items-center justify-between gap-4">
          <a href="#accueil" className="flex items-center gap-2 text-xl font-bold tracking-tight">
            <span aria-hidden="true" className="size-2.5 rounded-full bg-warm-ochre" />
            AgroPilot
          </a>
          <nav aria-label="Navigation principale" className="hidden items-center gap-8 lg:flex">
            {navLinks.map(({ label, href }) => (
              <a key={href} href={href} className="text-sm font-medium hover:underline">{label}</a>
            ))}
          </nav>
          <PillButton href="#roadmap" variant="outlined" className="hidden lg:inline-flex">
            Feuille de route
          </PillButton>
          <button
            type="button"
            className="rounded-full border border-border p-2.5 lg:hidden"
            aria-expanded={menuOpen}
            aria-controls="menu-mobile"
            aria-label={menuOpen ? 'Fermer le menu' : 'Ouvrir le menu'}
            onClick={() => setMenuOpen(!menuOpen)}
          >
            {menuOpen ? <X size={22} aria-hidden="true" /> : <Menu size={22} aria-hidden="true" />}
          </button>
        </div>
        <nav id="menu-mobile" aria-label="Navigation mobile" hidden={!menuOpen} className="border-t border-border py-2 lg:hidden">
          {[...navLinks, { label: 'Feuille de route', href: '#roadmap' }].map(({ label, href }) => (
            <a key={href} href={href} onClick={() => setMenuOpen(false)} className="block py-3 font-medium hover:underline">
              {label}
            </a>
          ))}
        </nav>
      </div>
    </header>
  )
}
