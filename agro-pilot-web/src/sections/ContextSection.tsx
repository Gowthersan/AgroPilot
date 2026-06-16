import SectionReveal from '@/components/SectionReveal'
import HarvestDataGrid from '@/effects/HarvestDataGrid'

export default function ContextSection() {
  return (
    <section id="contexte" className="bg-white py-24 lg:py-32">
      <div className="section-container">
        <div className="grid grid-cols-1 lg:grid-cols-5 gap-12 lg:gap-16">
          {/* Left: Text Content */}
          <div className="lg:col-span-2">
            <SectionReveal>
              <p className="font-body text-sm uppercase tracking-[0.2em] text-moss-green mb-4">
                Contexte & Problématique
              </p>
              <h2 className="font-display text-4xl lg:text-[56px] text-deep-canopy leading-[1.1] tracking-[-1.5px] mb-8">
                Un potentiel immense, des défis concrets
              </h2>
            </SectionReveal>

            <SectionReveal delay={0.2}>
              <p className="font-body text-base text-deep-canopy/70 leading-relaxed mb-8">
                Le Gabon dispose d'un potentiel agricole considérable, mais le secteur fait face 
                à des obstacles majeurs : l'accès limité aux experts agricoles, la faible disponibilité 
                des données locales, et la propagation rapide des maladies des cultures sans diagnostic 
                précoce. Pour de nombreux producteurs, l'identification des maladies reste impossible 
                sans l'intervention d'un technicien spécialisé.
              </p>
            </SectionReveal>

            <SectionReveal delay={0.3}>
              <ul className="space-y-4">
                {[
                  'Accès limité aux experts agricoles sur le terrain',
                  'Faible disponibilité des données locales de référence',
                  'Conseils techniques complexes et peu accessibles',
                ].map((item, i) => (
                  <li key={i} className="flex items-start gap-3">
                    <span className="w-2 h-2 rounded-full bg-warm-ochre mt-2 flex-shrink-0" />
                    <span className="font-body text-sm text-deep-canopy/80">{item}</span>
                  </li>
                ))}
              </ul>
            </SectionReveal>
          </div>

          {/* Right: Data Grid */}
          <div className="lg:col-span-3">
            <SectionReveal delay={0.2}>
              <HarvestDataGrid />
            </SectionReveal>
          </div>
        </div>
      </div>
    </section>
  )
}
