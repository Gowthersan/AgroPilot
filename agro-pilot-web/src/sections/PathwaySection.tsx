import SectionReveal from '@/components/SectionReveal'
import UserPathwaySequence from '@/effects/UserPathwaySequence'

export default function PathwaySection() {
  return (
    <section className="bg-deep-canopy py-24 lg:py-32">
      <div className="section-container">
        <div className="text-center max-w-[700px] mx-auto mb-16">
          <SectionReveal>
            <p className="font-body text-sm uppercase tracking-[0.2em] text-warm-ochre mb-4">
              Parcours Utilisateur
            </p>
            <h2 className="font-display text-4xl lg:text-[56px] text-sun-bleached leading-[1.1] tracking-[-1.5px]">
              Quatre étapes pour protéger vos cultures
            </h2>
          </SectionReveal>
        </div>

        <SectionReveal delay={0.2}>
          <UserPathwaySequence />
        </SectionReveal>
      </div>
    </section>
  )
}
