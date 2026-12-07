export default function VisionSection() {
  return (
    <section id="solution" className="section-container editorial-section">
      <div className="editorial-grid items-start">
        <div>
          <p className="eyebrow">Vision et solution</p>
          <h2 className="section-title">Un premier avis depuis le champ</h2>
        </div>
        <div className="reading-copy space-y-4">
          <p>AgroPilot cherche à rendre les premières vérifications plus accessibles aux producteurs gabonais. Le prototype mobile part d’une photo et du type de culture pour proposer une piste à examiner.</p>
          <p>L’objectif est aussi de garder une trace des symptômes pour comparer les observations au fil du temps et faciliter les échanges avec un technicien.</p>
        </div>
      </div>
      <img src="/images/img-solution-panorama.jpg" alt="" loading="lazy" className="mt-9 h-64 w-full rounded-card object-cover sm:h-[28rem]" />
    </section>
  )
}
