import SectionReveal from '@/components/SectionReveal'

export default function InnovationSection() {
  return (
    <section className="bg-white py-24 lg:py-32">
      <div className="section-container">
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-16 items-center">
          {/* Left: Visual */}
          <SectionReveal>
            <div className="relative flex items-center justify-center h-[400px]">
              {/* Pulsing Circles */}
              <div className="relative w-[300px] h-[300px]">
                <div
                  className="pulse-circle absolute inset-0 rounded-full border-2 border-lush-green/30"
                  style={{ animationDelay: '0s' }}
                />
                <div
                  className="pulse-circle absolute inset-4 rounded-full border-2 border-lush-green/40"
                  style={{ animationDelay: '0.5s' }}
                />
                <div
                  className="pulse-circle absolute inset-8 rounded-full border-2 border-lush-green/50"
                  style={{ animationDelay: '1s' }}
                />
                {/* Center */}
                <div className="absolute inset-16 rounded-full bg-lush-green flex items-center justify-center">
                  <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
                    <path d="M12 2a10 10 0 1 0 10 10A10 10 0 0 0 12 2zm0 18a8 8 0 1 1 8-8 8 8 0 0 1-8 8z"/>
                    <path d="M12 6v6l4 2"/>
                    <circle cx="12" cy="12" r="1"/>
                  </svg>
                </div>
              </div>

              {/* Floating Data Points */}
              <div className="absolute top-10 left-10 bg-white rounded-lg shadow-md px-3 py-2 text-xs font-body text-deep-canopy">
                <span className="text-lush-green font-semibold">94%</span> Précision
              </div>
              <div className="absolute bottom-10 right-10 bg-white rounded-lg shadow-md px-3 py-2 text-xs font-body text-deep-canopy">
                <span className="text-warm-ochre font-semibold">3.2s</span> Temps de réponse
              </div>
              <div className="absolute top-1/2 right-0 bg-white rounded-lg shadow-md px-3 py-2 text-xs font-body text-deep-canopy">
                <span className="text-lush-green font-semibold">15K+</span> Images analysées
              </div>
            </div>
          </SectionReveal>

          {/* Right: Text */}
          <div>
            <SectionReveal>
              <p className="font-body text-sm uppercase tracking-[0.2em] text-moss-green mb-4">
                Innovation
              </p>
              <h2 className="font-display text-4xl lg:text-[56px] text-deep-canopy leading-[1.1] tracking-[-1.5px] mb-6">
                L'apprentissage continu au service du terrain
              </h2>
            </SectionReveal>

            <SectionReveal delay={0.2}>
              <p className="font-body text-base text-deep-canopy/70 leading-relaxed mb-6">
                Notre modèle d'intelligence artificielle repose sur le Transfer Learning, une approche 
                qui permet d'adapter des modèles pré-entraînés sur des millions d'images aux spécificités 
                des cultures gabonaises. Chaque diagnostic, chaque correction expert et chaque retour 
                utilisateur enrichit notre base de données locale.
              </p>
            </SectionReveal>

            <SectionReveal delay={0.3}>
              <p className="font-body text-base text-deep-canopy/70 leading-relaxed mb-8">
                Ce mécanisme d'amélioration continue assure que le système devient de plus en plus 
                précis au fil du temps, parfaitement adapté au contexte agricole de l'Afrique Centrale. 
                Les données sont structurées, anonymisées et gouvernées selon des protocoles stricts 
                de confidentialité.
              </p>
            </SectionReveal>

            <SectionReveal delay={0.4}>
              <div className="grid grid-cols-2 gap-4">
                {[
                  { label: 'Précision du modèle', value: '94%' },
                  { label: 'Temps de réponse', value: '< 3.2s' },
                  { label: 'Cultures couvertes', value: '5+' },
                  { label: 'Images collectées', value: '15K+' },
                ].map((stat, i) => (
                  <div key={i} className="bg-light-sage rounded-xl p-4">
                    <p className="font-display text-2xl text-deep-canopy">{stat.value}</p>
                    <p className="font-body text-xs text-deep-canopy/60 mt-1">{stat.label}</p>
                  </div>
                ))}
              </div>
            </SectionReveal>
          </div>
        </div>
      </div>
    </section>
  )
}
