import { useState, useEffect } from 'react'
import gsap from 'gsap'
import { ScrollToPlugin } from 'gsap/ScrollToPlugin'
import useScrollSpy from '@/hooks/useScrollSpy'
import PillButton from './PillButton'

gsap.registerPlugin(ScrollToPlugin)

const navLinks = [
  { label: 'Contexte', href: '#contexte' },
  { label: 'Solution', href: '#solution' },
  { label: 'Fonctionnalités', href: '#fonctionnalites' },
  { label: 'Écosystème', href: '#ecosysteme' },
  { label: 'Équipe', href: '#equipe' },
]

export default function Header() {
  const [scrolled, setScrolled] = useState(false)
  const [mobileOpen, setMobileOpen] = useState(false)
  const activeSection = useScrollSpy(navLinks.map(l => l.href.slice(1)))

  useEffect(() => {
    const handleScroll = () => setScrolled(window.scrollY > 50)
    window.addEventListener('scroll', handleScroll, { passive: true })
    return () => window.removeEventListener('scroll', handleScroll)
  }, [])

  const handleNavClick = (e: React.MouseEvent<HTMLAnchorElement>, href: string) => {
    e.preventDefault()
    const target = document.querySelector(href)
    if (target) {
      gsap.to(window, {
        duration: 1,
        scrollTo: { y: target, offsetY: 80 },
        ease: 'power3.inOut',
      })
    }
    setMobileOpen(false)
  }

  return (
    <header
      className={`fixed top-0 left-0 right-0 z-50 transition-all duration-300 ${
        scrolled
          ? 'bg-sun-bleached/95 backdrop-blur-md shadow-sm'
          : 'bg-transparent'
      }`}
    >
      <div className="section-container">
        <div className="flex items-center justify-between h-20">
          {/* Logo */}
          <a
            href="#"
            onClick={(e) => {
              e.preventDefault()
              gsap.to(window, { duration: 1, scrollTo: 0, ease: 'power3.inOut' })
            }}
            className="font-display text-2xl text-deep-canopy tracking-tight"
          >
            TerreFlow
          </a>

          {/* Desktop Nav */}
          <nav className="hidden lg:flex items-center gap-8">
            {navLinks.map(link => (
              <a
                key={link.href}
                href={link.href}
                onClick={(e) => handleNavClick(e, link.href)}
                className={`font-body text-sm font-medium transition-colors duration-300 ${
                  activeSection === link.href.slice(1)
                    ? 'text-lush-green'
                    : 'text-deep-canopy/70 hover:text-lush-green'
                }`}
              >
                {link.label}
              </a>
            ))}
          </nav>

          {/* CTA */}
          <div className="hidden lg:block">
            <PillButton
              href="#cta"
              onClick={() => {
                const target = document.querySelector('#cta')
                if (target) {
                  gsap.to(window, {
                    duration: 1,
                    scrollTo: { y: target, offsetY: 80 },
                    ease: 'power3.inOut',
                  })
                }
              }}
            >
              Rejoindre l'écosystème
            </PillButton>
          </div>

          {/* Mobile Hamburger */}
          <button
            className="lg:hidden p-2 text-deep-canopy"
            onClick={() => setMobileOpen(!mobileOpen)}
            aria-label="Toggle menu"
          >
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              {mobileOpen ? (
                <>
                  <line x1="18" y1="6" x2="6" y2="18" />
                  <line x1="6" y1="6" x2="18" y2="18" />
                </>
              ) : (
                <>
                  <line x1="3" y1="6" x2="21" y2="6" />
                  <line x1="3" y1="12" x2="21" y2="12" />
                  <line x1="3" y1="18" x2="21" y2="18" />
                </>
              )}
            </svg>
          </button>
        </div>
      </div>

      {/* Mobile Menu */}
      {mobileOpen && (
        <div className="lg:hidden bg-sun-bleached/98 backdrop-blur-md border-t border-light-sage">
          <nav className="section-container py-6 flex flex-col gap-4">
            {navLinks.map(link => (
              <a
                key={link.href}
                href={link.href}
                onClick={(e) => handleNavClick(e, link.href)}
                className={`font-body text-base font-medium py-2 transition-colors ${
                  activeSection === link.href.slice(1)
                    ? 'text-lush-green'
                    : 'text-deep-canopy/70'
                }`}
              >
                {link.label}
              </a>
            ))}
            <PillButton
              href="#cta"
              variant="filled"
              className="mt-2 w-full"
              onClick={() => {
                const target = document.querySelector('#cta')
                if (target) {
                  gsap.to(window, {
                    duration: 1,
                    scrollTo: { y: target, offsetY: 80 },
                    ease: 'power3.inOut',
                  })
                }
                setMobileOpen(false)
              }}
            >
              Rejoindre l'écosystème
            </PillButton>
          </nav>
        </div>
      )}
    </header>
  )
}
