import TeamExpertiseMosaic from '@/effects/TeamExpertiseMosaic'

export default function TeamSection() {
  return (
    <section id="equipe" className="section-container editorial-section">
      <p className="eyebrow">Équipe et partenaires</p>
      <h2 className="section-title">Les compétences à réunir pour le pilote</h2>
      <p className="reading-copy mb-7 mt-5">
        Les essais devront associer des compétences en agronomie, en analyse d’images et en accompagnement de terrain.
        Les portraits ci-dessous illustrent les rôles envisagés.
      </p>
      <TeamExpertiseMosaic />
    </section>
  )
}
