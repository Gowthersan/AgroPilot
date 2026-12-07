import { ArrowDown, ArrowUpRight } from 'lucide-react'
import PillButton from '@/components/PillButton'

export default function HeroSection() {
  return (
    <section className="section-container pb-12 pt-14 sm:pb-20 sm:pt-20">
      <p className="eyebrow">Projet agricole · Gabon</p>
      <div className="mt-5 grid items-end gap-7 lg:grid-cols-[1.5fr_1fr] lg:gap-14">
        <h1 className="text-balance text-[clamp(2.85rem,6.4vw,6rem)] font-bold leading-[0.98] tracking-[-0.065em]">
          Comprendre ce que révèle une feuille.
        </h1>
        <div>
          <p className="font-reading text-xl leading-snug text-secondary-foreground sm:text-2xl">
            AgroPilot développe un outil de diagnostic par photo pour aider les producteurs
            à interpréter les symptômes de leurs cultures et à préparer la suite.
          </p>
          <PillButton href="#parcours" className="mt-6 gap-3">
            Découvrir le parcours <ArrowDown size={16} aria-hidden="true" />
          </PillButton>
        </div>
      </div>
      <figure className="relative mt-10 overflow-hidden rounded-card bg-deep-canopy sm:mt-12">
        <img
          src="/images/img-hero-bg.jpg"
          alt=""
          className="h-[19rem] w-full object-cover sm:h-[28rem] lg:h-[34rem]"
          fetchPriority="high"
        />
        <figcaption className="absolute inset-x-0 bottom-0 flex items-center justify-between gap-3 bg-deep-canopy px-5 py-4 text-sm text-sun-bleached sm:px-7">
          <span>De l’observation au champ à la piste de diagnostic</span>
          <a href="#contexte" aria-label="Lire le contexte du projet" className="rounded-full p-2 hover:bg-white/10">
            <ArrowUpRight size={19} aria-hidden="true" />
          </a>
        </figcaption>
      </figure>
    </section>
  )
}
