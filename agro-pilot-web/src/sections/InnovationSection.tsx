export default function InnovationSection() {
  return (
    <section id="innovation" className="section-container editorial-section">
      <div className="editorial-grid items-center">
        <figure className="rounded-card bg-deep-canopy p-6 text-sun-bleached sm:p-8">
          <img src="/images/leaf-structure.png" alt="" loading="lazy" className="h-60 w-full object-contain sm:h-80" />
          <figcaption className="mt-4 text-sm text-sun-bleached/80">Illustration d’une feuille utilisée pour expliquer l’analyse visuelle.</figcaption>
        </figure>
        <div>
          <p className="eyebrow">Innovation</p>
          <h2 className="section-title">Des modèles à éprouver sur le terrain</h2>
          <div className="reading-copy mt-5 space-y-4">
            <p>Le prototype sélectionne un modèle d’analyse selon la culture renseignée. Le manioc, par exemple, dispose d’un modèle dédié.</p>
            <p>La lumière, le cadrage et l’état de la feuille peuvent influencer le résultat. Des essais sur des photos prises au champ doivent permettre d’identifier les erreurs récurrentes.</p>
            <p>Les corrections pourront alimenter un jeu de données pour des évaluations et un réentraînement ultérieurs.</p>
          </div>
        </div>
      </div>
    </section>
  )
}
