const specialties = [
  ['Agronomie', 'Relier les symptômes aux conditions de culture.', '/images/img-mosaic-1.jpg'],
  ['Analyse d’images', 'Évaluer les modèles et documenter leurs erreurs.', '/images/img-mosaic-2.jpg'],
  ['Coordination du pilote', 'Organiser les essais et le recueil des retours.', '/images/img-mosaic-3.jpg'],
  ['Accompagnement agricole', 'Aider les producteurs à décrire et suivre leurs observations.', '/images/img-mosaic-4.jpg'],
]

export default function TeamExpertiseMosaic() {
  return (
    <ul className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
      {specialties.map(([title, description, image]) => (
        <li key={title} className="overflow-hidden rounded-2xl border border-border bg-card">
          <img src={image} alt="" loading="lazy" className="aspect-[4/3] w-full object-cover object-top" />
          <div className="p-5">
            <h3 className="font-semibold">{title}</h3>
            <p className="mt-2 font-reading text-secondary-foreground">{description}</p>
          </div>
        </li>
      ))}
    </ul>
  )
}
