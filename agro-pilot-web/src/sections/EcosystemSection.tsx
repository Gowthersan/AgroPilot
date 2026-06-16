import { Users, Microscope, Building2 } from 'lucide-react'
import SectionReveal from '@/components/SectionReveal'

const actors = [
  {
    icon: Users,
    title: 'Agriculteurs & Coopératives',
    description: 'Accédez instantanément à un diagnostic préliminaire de vos cultures. Gérez vos parcelles, suivez l\'historique de santé de vos plants et recevez des recommandations adaptées à votre contexte local.',
    benefits: ['Diagnostic rapide 24/7', 'Gestion des parcelles', 'Recommandations localisées', 'Historique complet'],
  },
  {
    icon: Microscope,
    title: 'Techniciens & Experts',
    description: 'Validez et corrigez les diagnostics IA, enrichissez la base de connaissances et assurez la qualité des recommandations. Contribuez à l\'amélioration continue du modèle par votre expertise terrain.',
    benefits: ['Validation expert', 'Corrections de diagnostics', 'Enrichissement des données', 'Tableau de bord analytique'],
  },
  {
    icon: Building2,
    title: 'Institutions & Partenaires',
    description: 'Accédez à des données agricoles fiables et structurées pour vos politiques de sécurité alimentaire. Collaborez dans un écosystème transparent et moderne dédié à l\'agriculture gabonaise.',
    benefits: ['Données structurées', 'Rapports analytiques', 'Cartographie sanitaire', 'Collaboration multi-acteurs'],
  },
]

export default function EcosystemSection() {
  return (
    <section id="ecosysteme" className="bg-sun-bleached py-24 lg:py-32">
      <div className="section-container">
        <div className="text-center max-w-[700px] mx-auto mb-16">
          <SectionReveal>
            <p className="font-body text-sm uppercase tracking-[0.2em] text-moss-green mb-4">
              Écosystème de Production
            </p>
            <h2 className="font-display text-4xl lg:text-[56px] text-deep-canopy leading-[1.1] tracking-[-1.5px]">
              Un écosystème connecté pour l'Afrique Centrale
            </h2>
          </SectionReveal>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {actors.map((actor, i) => (
            <SectionReveal key={i} delay={i * 0.15}>
              <div className="bg-white rounded-card p-8 lg:p-10 h-full transition-all duration-500 hover:-translate-y-2 hover:shadow-lg">
                {/* Icon */}
                <div className="w-14 h-14 bg-lush-green/10 rounded-xl flex items-center justify-center mb-6">
                  <actor.icon size={28} className="text-lush-green" />
                </div>

                {/* Title */}
                <h3 className="font-display text-2xl text-deep-canopy mb-4">{actor.title}</h3>

                {/* Description */}
                <p className="font-body text-sm text-deep-canopy/70 leading-relaxed mb-6">
                  {actor.description}
                </p>

                {/* Benefits */}
                <ul className="space-y-2">
                  {actor.benefits.map((benefit, j) => (
                    <li key={j} className="flex items-center gap-2">
                      <span className="w-1.5 h-1.5 rounded-full bg-warm-ochre flex-shrink-0" />
                      <span className="font-body text-xs text-deep-canopy/60">{benefit}</span>
                    </li>
                  ))}
                </ul>
              </div>
            </SectionReveal>
          ))}
        </div>
      </div>
    </section>
  )
}
