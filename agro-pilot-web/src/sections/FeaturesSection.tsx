import { useRef, useEffect } from 'react'
import gsap from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'
import { Camera, Leaf, Map, BarChart3 } from 'lucide-react'
import SectionReveal from '@/components/SectionReveal'

const features = [
  {
    icon: Camera,
    title: 'Diagnostic Photo',
    description: 'Prenez une photo de votre plante et obtenez un diagnostic préliminaire en quelques secondes grâce à notre intelligence artificielle entraînée sur des milliers d\'images de cultures africaines.',
    image: '/images/img-feature-1.jpg',
  },
  {
    icon: Leaf,
    title: 'Recommandations',
    description: 'Recevez des conseils agricoles simples et prudents, validés par nos experts agronomes. Chaque recommandation est adaptée au contexte local gabonais.',
    image: '/images/img-feature-2.jpg',
  },
  {
    icon: Map,
    title: 'Gestion des Parcelles',
    description: 'Organisez vos parcelles, suivez l\'historique de vos diagnostics et gérez vos cultures de manière structurée. Une carte interactive vous permet de visualiser l\'état de santé de vos champs.',
    image: '/images/img-feature-3.jpg',
  },
  {
    icon: BarChart3,
    title: 'Dashboard Expert',
    description: 'Nos agronomes valident et corrigent les diagnostics pour améliorer continuellement le modèle IA. Un système de feedback assure la qualité et la fiabilité des recommandations.',
    image: '/images/img-feature-4.jpg',
  },
]

export default function FeaturesSection() {
  const cardsRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    const cards = cardsRef.current?.querySelectorAll('.feature-card')
    if (!cards) return

    cards.forEach((card, i) => {
      gsap.from(card, {
        y: 60,
        opacity: 0,
        duration: 1,
        delay: i * 0.15,
        ease: 'power3.out',
        scrollTrigger: {
          trigger: card,
          start: 'top 85%',
          once: true,
        },
      })
    })

    return () => {
      ScrollTrigger.getAll().forEach(st => st.kill())
    }
  }, [])

  return (
    <section id="fonctionnalites" className="bg-white py-24 lg:py-32">
      <div className="section-container">
        <div className="text-center max-w-[700px] mx-auto mb-16">
          <SectionReveal>
            <p className="font-body text-sm uppercase tracking-[0.2em] text-moss-green mb-4">
              Fonctionnalités Clés
            </p>
            <h2 className="font-display text-4xl lg:text-[56px] text-deep-canopy leading-[1.1] tracking-[-1.5px]">
              Tout ce dont vous avez besoin
            </h2>
          </SectionReveal>
        </div>

        <div ref={cardsRef} className="grid grid-cols-1 md:grid-cols-2 gap-8">
          {features.map((feature, i) => (
            <div
              key={i}
              className="feature-card group bg-light-sage rounded-card overflow-hidden transition-all duration-500 hover:-translate-y-2 hover:shadow-xl"
            >
              {/* Image */}
              <div className="h-48 overflow-hidden">
                <img
                  src={feature.image}
                  alt={feature.title}
                  className="w-full h-full object-cover transition-transform duration-700 group-hover:scale-105"
                />
              </div>

              {/* Content */}
              <div className="p-8">
                <div className="flex items-center gap-3 mb-4">
                  <div className="w-10 h-10 bg-lush-green rounded-lg flex items-center justify-center">
                    <feature.icon size={20} className="text-white" />
                  </div>
                  <h3 className="font-display text-2xl text-deep-canopy">{feature.title}</h3>
                </div>
                <p className="font-body text-sm text-deep-canopy/70 leading-relaxed">
                  {feature.description}
                </p>
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}
