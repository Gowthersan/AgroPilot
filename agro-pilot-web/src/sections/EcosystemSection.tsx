const roles = [
  ['Producteurs et coopératives', 'Documenter les symptômes observés et préciser les besoins de suivi au champ.'],
  ['Techniciens et agronomes', 'Confronter les pistes du prototype aux observations de terrain et formuler des corrections.'],
  ['Structures agricoles', 'Aider à cadrer les essais et la collecte de données dans les conditions locales.'],
]

export default function EcosystemSection() {
  return (
    <section id="ecosysteme" className="section-container editorial-section">
      <p className="eyebrow">Les usages envisagés</p>
      <h2 className="section-title">Qui pourrait contribuer aux essais ?</h2>
      <ul className="mt-8 grid gap-4 md:grid-cols-3">
        {roles.map(([title, description]) => (
          <li key={title} className="rounded-2xl border border-border bg-card p-6">
            <h3 className="text-lg font-semibold">{title}</h3>
            <p className="mt-3 font-reading text-lg leading-relaxed text-secondary-foreground">{description}</p>
          </li>
        ))}
      </ul>
    </section>
  )
}
