import { ArrowUp } from 'lucide-react'

const navigation = [
  { label: 'Contexte', href: '#contexte' },
  { label: 'Solution', href: '#solution' },
  { label: 'Parcours de diagnostic', href: '#parcours' },
  { label: 'Fonctionnalités', href: '#fonctionnalites' },
  { label: 'Écosystème', href: '#ecosysteme' },
  { label: 'Innovation', href: '#innovation' },
  { label: 'Feuille de route', href: '#roadmap' },
  { label: 'Équipe et partenaires', href: '#equipe' },
  { label: 'Participation', href: '#cta' },
]

export default function Footer() {
  return (
    <footer className="bg-deep-canopy text-sun-bleached">
      <div className="section-container py-12 sm:py-16">
        <div className="grid gap-9 sm:grid-cols-2 lg:grid-cols-[1.4fr_1fr_auto] lg:gap-14">
          <div className="sm:col-span-2 lg:col-span-1">
            <a href="#accueil" className="inline-flex items-center gap-2.5 rounded-sm text-3xl font-bold tracking-tight">
              <span aria-hidden="true" className="size-3 rounded-full bg-warm-ochre" />
              AgroPilot
            </a>
            <p className="mt-4 max-w-sm font-reading text-lg leading-relaxed text-sun-bleached/80">
              Projet de diagnostic agricole par photo au Gabon. AgroPilot développe un prototype
              pour aider les producteurs à comprendre les symptômes de leurs cultures.
            </p>
          </div>
          <nav aria-labelledby="footer-navigation">
            <h2 id="footer-navigation" className="text-sm font-semibold text-[#e5a18b]">Navigation</h2>
            <ul className="mt-4 grid gap-x-5 gap-y-3 text-sm text-sun-bleached/80 lg:grid-cols-2">
              {navigation.map(({ label, href }) => (
                <li key={href}>
                  <a href={href} className="underline-offset-4 hover:text-sun-bleached hover:underline">{label}</a>
                </li>
              ))}
            </ul>
          </nav>
          <div>
            <h2 className="text-sm font-semibold text-[#e5a18b]">Contact</h2>
            <address className="mt-4 space-y-3 text-sm not-italic text-sun-bleached/80">
              <p>Libreville, Gabon</p>
              <a href="mailto:contact@terreflow.ga" className="underline underline-offset-4 hover:text-sun-bleached">
                contact@terreflow.ga
              </a>
            </address>
          </div>
        </div>
        <div className="mt-10 flex flex-wrap items-center justify-between gap-4 border-t border-sun-bleached/25 pt-6 text-sm sm:mt-12">
          <p className="text-sun-bleached/80">© {new Date().getFullYear()} AgroPilot. Tous droits réservés.</p>
          <a href="#accueil" className="inline-flex items-center gap-2 rounded-sm font-medium underline-offset-4 hover:underline">
            Retour en haut <ArrowUp size={16} aria-hidden="true" />
          </a>
        </div>
      </div>
    </footer>
  )
}
