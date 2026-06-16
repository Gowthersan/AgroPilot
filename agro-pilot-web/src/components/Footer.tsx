export default function Footer() {
  return (
    <footer className="bg-deep-canopy text-sun-bleached py-16">
      <div className="section-container">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-12">
          {/* Brand */}
          <div className="md:col-span-2">
            <h3 className="font-display text-3xl mb-4">TerreFlow</h3>
            <p className="font-body text-sm text-sun-bleached/70 max-w-md leading-relaxed">
              Infrastructure numérique agricole pour le Gabon et l'Afrique Centrale. 
              Diagnostic intelligent par IA, collecte de données locales et modernisation 
              de l'écosystème de production.
            </p>
          </div>

          {/* Links */}
          <div>
            <h4 className="font-body text-sm font-semibold uppercase tracking-wider mb-4 text-warm-ochre">
              Navigation
            </h4>
            <ul className="space-y-3">
              {['Contexte', 'Solution', 'Fonctionnalités', 'Écosystème', 'Roadmap'].map(item => (
                <li key={item}>
                  <a
                    href={`#${item.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '')}`}
                    className="font-body text-sm text-sun-bleached/60 hover:text-sun-bleached transition-colors"
                  >
                    {item}
                  </a>
                </li>
              ))}
            </ul>
          </div>

          {/* Contact */}
          <div>
            <h4 className="font-body text-sm font-semibold uppercase tracking-wider mb-4 text-warm-ochre">
              Contact
            </h4>
            <ul className="space-y-3">
              <li className="font-body text-sm text-sun-bleached/60">
                contact@terreflow.ga
              </li>
              <li className="font-body text-sm text-sun-bleached/60">
                Libreville, Gabon
              </li>
            </ul>
          </div>
        </div>

        <div className="mt-16 pt-8 border-t border-sun-bleached/10 flex flex-col md:flex-row justify-between items-center gap-4">
          <p className="font-body text-xs text-sun-bleached/40">
            &copy; {new Date().getFullYear()} TerreFlow - AgriScan IA Gabon. Tous droits réservés.
          </p>
          <div className="flex gap-6">
            <a href="#" className="font-body text-xs text-sun-bleached/40 hover:text-sun-bleached/70 transition-colors">
              Mentions légales
            </a>
            <a href="#" className="font-body text-xs text-sun-bleached/40 hover:text-sun-bleached/70 transition-colors">
              Politique de confidentialité
            </a>
          </div>
        </div>
      </div>
    </footer>
  )
}
