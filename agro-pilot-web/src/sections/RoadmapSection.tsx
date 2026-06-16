import { useRef, useEffect } from 'react'
import gsap from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'
import SectionReveal from '@/components/SectionReveal'

const phases = [
  {
    phase: 'Phase 1',
    duration: '1 semaine',
    title: 'Cadrage & Conception',
    description: 'Définition des classes cibles de maladies, création des maquettes utilisateur, établissement du protocole de collecte de données et architecture technique.',
    status: 'completed',
  },
  {
    phase: 'Phase 2',
    duration: '2 semaines',
    title: 'Prototype IA',
    description: 'Développement du notebook d\'analyse, nettoyage du dataset, entraînement du modèle baseline et rapport d\'évaluation des performances.',
    status: 'completed',
  },
  {
    phase: 'Phase 3',
    duration: '2 semaines',
    title: 'Développement Backend & Mobile',
    description: 'Construction de l\'API d\'authentification, gestion des parcelles et diagnostics. Développement de l\'application mobile avec caméra et historique.',
    status: 'in-progress',
  },
  {
    phase: 'Phase 4',
    duration: '1-2 semaines',
    title: 'Dashboard Expert',
    description: 'Interface de validation et correction des diagnostics par les agronomes experts. Système d\'export des datasets validés pour réentraînement.',
    status: 'upcoming',
  },
  {
    phase: 'Phase 5',
    duration: '1 semaine',
    title: 'Déploiement Pilote',
    description: 'Mise en production sur infrastructure cloud, configuration du monitoring, documentation utilisateur et formation des premiers utilisateurs.',
    status: 'upcoming',
  },
  {
    phase: 'Phase 6',
    duration: '4-8 semaines',
    title: 'Terrain Pilote & Itération',
    description: 'Collecte de données terrain, intégration des retours utilisateurs, corrections et amélioration du dataset. Constitution du dataset v2.',
    status: 'upcoming',
  },
]

export default function RoadmapSection() {
  const lineRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    const line = lineRef.current
    if (!line) return

    gsap.fromTo(
      line,
      { scaleY: 0, transformOrigin: 'top' },
      {
        scaleY: 1,
        duration: 2,
        ease: 'power2.out',
        scrollTrigger: {
          trigger: line,
          start: 'top 80%',
          end: 'bottom 20%',
          scrub: true,
        },
      }
    )

    return () => {
      ScrollTrigger.getAll().forEach(st => st.kill())
    }
  }, [])

  return (
    <section className="bg-sun-bleached py-24 lg:py-32">
      <div className="section-container">
        <div className="text-center max-w-[700px] mx-auto mb-16">
          <SectionReveal>
            <p className="font-body text-sm uppercase tracking-[0.2em] text-moss-green mb-4">
              Roadmap
            </p>
            <h2 className="font-display text-4xl lg:text-[56px] text-deep-canopy leading-[1.1] tracking-[-1.5px]">
              Notre feuille de route
            </h2>
          </SectionReveal>
        </div>

        <div className="max-w-[800px] mx-auto relative">
          {/* Vertical Line */}
          <div
            ref={lineRef}
            className="absolute left-4 lg:left-1/2 top-0 bottom-0 w-[2px] bg-warm-ochre/30 lg:-translate-x-px"
          />

          {/* Phases */}
          <div className="space-y-12">
            {phases.map((phase, i) => (
              <SectionReveal key={i} delay={i * 0.1}>
                <div className={`relative flex items-start gap-8 ${i % 2 === 0 ? 'lg:flex-row' : 'lg:flex-row-reverse'}`}>
                  {/* Timeline Dot */}
                  <div className="absolute left-4 lg:left-1/2 w-4 h-4 rounded-full border-2 border-warm-ochre bg-sun-bleached z-10 lg:-translate-x-1/2 mt-1.5">
                    {phase.status === 'completed' && (
                      <div className="w-full h-full rounded-full bg-warm-ochre" />
                    )}
                    {phase.status === 'in-progress' && (
                      <div className="w-full h-full rounded-full bg-warm-ochre animate-pulse" />
                    )}
                  </div>

                  {/* Content */}
                  <div className={`ml-12 lg:ml-0 lg:w-1/2 ${i % 2 === 0 ? 'lg:pr-16' : 'lg:pl-16'}`}>
                    <div className="bg-white rounded-card p-6 lg:p-8 shadow-sm hover:shadow-md transition-shadow">
                      <div className="flex items-center gap-3 mb-3">
                        <span className={`font-body text-xs font-semibold uppercase tracking-wider px-3 py-1 rounded-pill ${
                          phase.status === 'completed'
                            ? 'bg-lush-green/10 text-lush-green'
                            : phase.status === 'in-progress'
                            ? 'bg-warm-ochre/10 text-warm-ochre'
                            : 'bg-light-sage text-deep-canopy/50'
                        }`}>
                          {phase.phase}
                        </span>
                        <span className="font-body text-xs text-deep-canopy/40">{phase.duration}</span>
                      </div>
                      <h3 className="font-display text-xl text-deep-canopy mb-2">{phase.title}</h3>
                      <p className="font-body text-sm text-deep-canopy/60 leading-relaxed">{phase.description}</p>
                    </div>
                  </div>

                  {/* Spacer for alternating layout */}
                  <div className="hidden lg:block lg:w-1/2" />
                </div>
              </SectionReveal>
            ))}
          </div>
        </div>
      </div>
    </section>
  )
}
