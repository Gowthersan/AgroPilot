import SectionReveal from '@/components/SectionReveal'

export default function VisionSection() {
  return (
    <section id="solution" className="bg-sun-bleached py-24 lg:py-32">
      <div className="section-container">
        <div className="text-center max-w-[700px] mx-auto mb-16">
          <SectionReveal>
            <p className="font-body text-sm uppercase tracking-[0.2em] text-moss-green mb-4">
              Vision & Solution
            </p>
            <h2 className="font-display text-4xl lg:text-[56px] text-deep-canopy leading-[1.1] tracking-[-1.5px] mb-6">
              AgriScan IA : Votre assistant agricole intelligent
            </h2>
          </SectionReveal>
          <SectionReveal delay={0.2}>
            <p className="font-body text-lg text-deep-canopy/70 leading-relaxed">
              Notre application mobile combine vision par ordinateur et expertise agronomique 
              locale pour offrir un premier diagnostic instantané, partout, tout le temps.
            </p>
          </SectionReveal>
        </div>

        {/* Panoramic Image */}
        <SectionReveal delay={0.3}>
          <div className="relative rounded-card overflow-hidden">
            <img
              src="/images/img-solution-panorama.jpg"
              alt="Exploitation agricole moderne au Gabon"
              className="w-full h-[400px] lg:h-[500px] object-cover"
            />
            {/* Floating Badge */}
            <div className="absolute bottom-8 left-8 bg-white/95 backdrop-blur-sm rounded-card px-6 py-4 shadow-lg flex items-center gap-4">
              <div className="w-12 h-12 bg-lush-green rounded-full flex items-center justify-center">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                  <circle cx="12" cy="12" r="3"/>
                  <path d="M12 2v4M12 18v4M4.93 4.93l2.83 2.83M16.24 16.24l2.83 2.83M2 12h4M18 12h4M4.93 19.07l2.83-2.83M16.24 7.76l2.83-2.83"/>
                </svg>
              </div>
              <div>
                <p className="font-body text-sm font-semibold text-deep-canopy">Scan IA</p>
                <p className="font-body text-xs text-deep-canopy/60">Diagnostic en 3 secondes</p>
              </div>
            </div>
          </div>
        </SectionReveal>
      </div>
    </section>
  )
}
