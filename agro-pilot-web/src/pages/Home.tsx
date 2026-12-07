import Header from '@/components/Header'
import Footer from '@/components/Footer'
import HeroSection from '@/sections/HeroSection'
import ContextSection from '@/sections/ContextSection'
import VisionSection from '@/sections/VisionSection'
import FeaturesSection from '@/sections/FeaturesSection'
import PathwaySection from '@/sections/PathwaySection'
import EcosystemSection from '@/sections/EcosystemSection'
import InnovationSection from '@/sections/InnovationSection'
import RoadmapSection from '@/sections/RoadmapSection'
import TeamSection from '@/sections/TeamSection'
import CTASection from '@/sections/CTASection'

export default function Home() {
  return (
    <div id="accueil" className="min-h-screen">
      <a href="#contenu" className="sr-only focus:not-sr-only focus:absolute focus:z-50 focus:bg-card focus:p-4">
        Aller au contenu
      </a>
      <Header />
      <main id="contenu" tabIndex={-1}>
        <HeroSection />
        <ContextSection />
        <VisionSection />
        <PathwaySection />
        <FeaturesSection />
        <EcosystemSection />
        <InnovationSection />
        <RoadmapSection />
        <TeamSection />
        <CTASection />
      </main>
      <Footer />
    </div>
  )
}
