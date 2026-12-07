import PillButton from '@/components/PillButton'

export default function CTASection() {
  return (
    <section id="cta" className="section-container pb-12 sm:pb-20">
      <div className="rounded-card bg-deep-canopy p-6 text-sun-bleached sm:p-12">
        <h2 className="section-title">Les prochaines possibilités de participation</h2>
        <p className="mt-4 max-w-prose font-reading text-xl leading-relaxed text-sun-bleached/85">
          La participation au pilote dépendra du cadrage des essais. Producteurs, techniciens et structures agricoles
          peuvent consulter les contributions envisagées et les étapes de préparation.
        </p>
        <div className="mt-7 flex flex-wrap gap-3">
          <PillButton href="#ecosysteme" className="bg-sun-bleached text-deep-canopy hover:bg-light-sage">Voir les contributions envisagées</PillButton>
          <PillButton href="#roadmap" variant="outlined" className="border-sun-bleached/40 text-sun-bleached hover:bg-sun-bleached hover:text-deep-canopy">
            Lire la feuille de route
          </PillButton>
        </div>
      </div>
    </section>
  )
}
