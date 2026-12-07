const milestones = [
  ['Évaluer le diagnostic au champ', 'Tester les résultats sur des photos prises dans des conditions variées et repérer les cas qui exigent une vérification humaine.'],
  ['Organiser la relecture des résultats', 'Préparer un parcours pour les techniciens, documenter leurs corrections et définir les règles de collecte des photos.'],
  ['Préparer une expérimentation pilote', 'Définir les conditions de participation, accompagner les premiers utilisateurs et ajuster le prototype à partir de leurs retours.'],
]

export default function RoadmapSection() {
  return (
    <section id="roadmap" className="section-container editorial-section">
      <div className="editorial-grid">
        <div>
          <p className="eyebrow">Les prochaines étapes</p>
          <h2 className="section-title">Préparer les essais sur le terrain</h2>
          <p className="reading-copy mt-5">Ces étapes restent à mener. Les dates du pilote seront précisées une fois les essais cadrés.</p>
        </div>
        <ol className="divide-y divide-border border-y border-border">
          {milestones.map(([title, description], index) => (
            <li key={title} className="grid grid-cols-[2rem_1fr] gap-3 py-5">
              <span className="font-semibold text-accent">{index + 1}.</span>
              <div>
                <h3 className="text-lg font-semibold">{title}</h3>
                <p className="mt-2 font-reading text-lg leading-relaxed text-secondary-foreground">{description}</p>
              </div>
            </li>
          ))}
        </ol>
      </div>
    </section>
  )
}
