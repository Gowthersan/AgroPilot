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
    <div className="min-h-screen bg-sun-bleached">
      <Header />
      <main>
        <HeroSection />
        <ContextSection />
        <VisionSection />
        <FeaturesSection />
        <PathwaySection />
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
