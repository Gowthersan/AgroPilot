import SectionReveal from '@/components/SectionReveal'
import PillButton from '@/components/PillButton'

export default function CTASection() {
  return (
    <section id="cta" className="bg-white py-24 lg:py-32">
      <div className="section-container">
        <div className="relative overflow-hidden rounded-card bg-deep-canopy p-12 lg:p-20 text-center">
          {/* Decorative Elements */}
          <div className="absolute top-0 left-0 w-64 h-64 bg-lush-green/10 rounded-full -translate-x-1/2 -translate-y-1/2" />
          <div className="absolute bottom-0 right-0 w-96 h-96 bg-warm-ochre/10 rounded-full translate-x-1/3 translate-y-1/3" />

          <div className="relative z-10 max-w-[700px] mx-auto">
            <SectionReveal>
              <h2 className="font-display text-4xl lg:text-[56px] text-sun-bleached leading-[1.1] tracking-[-1.5px] mb-6">
                Prêt à transformer l'agriculture gabonaise ?
              </h2>
            </SectionReveal>

            <SectionReveal delay={0.2}>
              <p className="font-body text-lg text-sun-bleached/70 mb-10 leading-relaxed">
                Rejoignez notre écosystème et contribuez à bâtir une agriculture plus intelligente, 
                plus résiliente et plus prospère pour le Gabon et l'Afrique Centrale.
              </p>
            </SectionReveal>

            <SectionReveal delay={0.3}>
              <div className="flex flex-col sm:flex-row gap-4 justify-center">
                <PillButton variant="ochre">
                  Rejoindre l'écosystème
                </PillButton>
                <PillButton variant="outlined" className="border-sun-bleached/30 text-sun-bleached hover:bg-sun-bleached hover:text-deep-canopy">
                  Demander une démo
                </PillButton>
              </div>
            </SectionReveal>
          </div>
        </div>
      </div>
    </section>
  )
}
