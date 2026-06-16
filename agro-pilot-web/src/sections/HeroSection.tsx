import { useRef, useEffect } from 'react'
import gsap from 'gsap'
import CropScannerVisualizer from '@/effects/CropScannerVisualizer'
import PillButton from '@/components/PillButton'

export default function HeroSection() {
  const sectionRef = useRef<HTMLElement>(null)
  const videoRef = useRef<HTMLVideoElement>(null)

  useEffect(() => {
    const section = sectionRef.current
    if (!section) return

    const elements = section.querySelectorAll('.hero-animate')
    gsap.from(elements, {
      y: 60,
      opacity: 0,
      duration: 1.4,
      stagger: 0.2,
      ease: 'power3.out',
      delay: 0.3,
    })
  }, [])

  return (
    <section
      ref={sectionRef}
      className="relative min-h-screen flex flex-col items-center justify-center overflow-hidden bg-sun-bleached"
    >
      {/* Background Video */}
      <video
        ref={videoRef}
        autoPlay
        muted
        loop
        playsInline
        className="absolute inset-0 w-full h-full object-cover opacity-20"
      >
        <source src="/videos/vid-hero-loop.mp4" type="video/mp4" />
      </video>

      {/* Background Image Overlay */}
      <div
        className="absolute inset-0 bg-cover bg-center opacity-10"
        style={{ backgroundImage: 'url(/images/img-hero-bg.jpg)' }}
      />

      {/* Gradient Overlay */}
      <div className="absolute inset-0 bg-gradient-to-b from-sun-bleached/60 via-sun-bleached/40 to-sun-bleached" />

      {/* Content */}
      <div className="relative z-10 section-container text-center py-32">
        <div className="max-w-[900px] mx-auto">
          {/* Label */}
          <p className="hero-animate font-body text-sm uppercase tracking-[0.3em] text-moss-green mb-6">
            Intelligence Artificielle Agricole
          </p>

          {/* Title */}
          <h1 className="hero-animate font-display text-5xl sm:text-6xl lg:text-[80px] text-deep-canopy leading-[1.1] tracking-[-2px] mb-8 text-balance">
            Modernisons l'agriculture gabonaise, plante par plante
          </h1>

          {/* Subtitle */}
          <p className="hero-animate font-body text-lg sm:text-xl text-deep-canopy/80 max-w-[600px] mx-auto mb-12 leading-relaxed">
            Une infrastructure numérique dédiée au diagnostic intelligent des cultures 
            et à la sécurité alimentaire de demain.
          </p>

          {/* CTA */}
          <div className="hero-animate">
            <PillButton
              href="#contexte"
              variant="outlined"
              onClick={() => {
                const target = document.querySelector('#contexte')
                if (target) {
                  gsap.to(window, {
                    duration: 1,
                    scrollTo: { y: target, offsetY: 80 },
                    ease: 'power3.inOut',
                  })
                }
              }}
            >
              Découvrir la vision
            </PillButton>
          </div>

          {/* Scanner Visualizer */}
          <div className="hero-animate mt-16">
            <CropScannerVisualizer />
          </div>
        </div>
      </div>
    </section>
  )
}
