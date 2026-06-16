import SectionReveal from '@/components/SectionReveal'
import TeamExpertiseMosaic from '@/effects/TeamExpertiseMosaic'

export default function TeamSection() {
  return (
    <section id="equipe" className="bg-deep-canopy py-24 lg:py-32">
      <div className="section-container">
        <div className="text-center max-w-[700px] mx-auto mb-16">
          <SectionReveal>
            <p className="font-body text-sm uppercase tracking-[0.2em] text-warm-ochre mb-4">
              Équipe & Partenaires
            </p>
            <h2 className="font-display text-4xl lg:text-[56px] text-sun-bleached leading-[1.1] tracking-[-1.5px]">
              Des experts passionnés au service de l'agriculture
            </h2>
          </SectionReveal>
          <SectionReveal delay={0.2}>
            <p className="font-body text-base text-sun-bleached/70 mt-6 leading-relaxed">
              Notre équipe réunit agronomes, data scientists, développeurs et coordinateurs 
              de projet, tous dédiés à la modernisation de l'agriculture gabonaise par l'innovation 
              technologique.
            </p>
          </SectionReveal>
        </div>

        <SectionReveal delay={0.3}>
          <TeamExpertiseMosaic />
        </SectionReveal>
      </div>
    </section>
  )
}
