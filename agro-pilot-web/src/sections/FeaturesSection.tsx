const features = [
  ['Analyse par photo', 'Le backend du prototype sélectionne un modèle selon la culture renseignée, avec un modèle dédié au manioc.', '1'],
  ['Recommandations prudentes', 'Le prototype propose des points à vérifier à partir des résultats. Des symptômes persistants ou un résultat incertain justifient un avis de terrain.', '2'],
  ['Parcelles et historique', 'Le code prévoit l’enregistrement des diagnostics et leur association à une culture ou à une parcelle.', '3'],
  ['Retours sur le résultat', 'Le backend permet de signaler un résultat utile ou de transmettre une correction. Une interface de relecture pour les experts reste à préparer.', '4'],
]

export default function FeaturesSection() {
  return (
    <section id="fonctionnalites" className="section-container editorial-section">
      <div className="editorial-grid items-end">
        <div>
          <p className="eyebrow">État du projet</p>
          <h2 className="section-title">Ce qui existe dans le prototype</h2>
        </div>
        <p className="reading-copy">
          Un prototype mobile et une API de diagnostic figurent dans le projet.
          Le site vitrine présente leur fonctionnement. L’accès public à l’application reste à confirmer.
        </p>
      </div>
      <ul className="mt-8 grid gap-5 sm:grid-cols-2">
        {features.map(([title, description, image]) => (
          <li key={title} className="overflow-hidden rounded-2xl border border-border bg-card">
            <img src={`/images/img-feature-${image}.jpg`} alt="" loading="lazy" className="aspect-[2/1] w-full object-cover" />
            <div className="p-6">
              <h3 className="text-xl font-semibold">{title}</h3>
              <p className="mt-2 font-reading text-lg leading-relaxed text-secondary-foreground">{description}</p>
            </div>
          </li>
        ))}
      </ul>
    </section>
  )
}
