const steps = [
  {
    title: 'Photographier le symptôme',
    description: 'Prenez une photo nette, en lumière naturelle, où la partie atteinte est bien visible.',
  },
  {
    title: 'Préciser la culture',
    description: 'Indiquez la plante concernée. Le prototype s’appuie sur ce renseignement pour choisir le modèle d’analyse.',
  },
  {
    title: 'Examiner la piste proposée',
    description: 'Comparez le résultat à vos observations sur la parcelle. En cas de doute, demandez l’avis d’un technicien agricole avant d’intervenir.',
  },
]

export default function PathwaySection() {
  return (
    <section id="parcours" className="section-container pb-16 sm:pb-24">
      <div className="rounded-card bg-deep-canopy p-6 text-sun-bleached sm:p-12">
        <p className="eyebrow text-[#e5a18b]">Le parcours de diagnostic</p>
        <h2 className="section-title">De la photo à une première piste</h2>
        <ol className="mt-9 grid gap-8 md:grid-cols-3">
          {steps.map((step, index) => (
            <li key={step.title} className="border-t border-sun-bleached/25 pt-5">
              <span className="text-sm font-semibold text-[#e5a18b]">Étape {index + 1}</span>
              <h3 className="mt-2 text-xl font-semibold">{step.title}</h3>
              <p className="mt-3 font-reading text-lg leading-relaxed text-sun-bleached/85">{step.description}</p>
            </li>
          ))}
        </ol>
      </div>
    </section>
  )
}
