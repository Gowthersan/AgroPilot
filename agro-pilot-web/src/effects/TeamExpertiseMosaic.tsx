import { useRef, useEffect } from 'react'
import gsap from 'gsap'

const teamMembers = [
  { name: 'Dr. Jean Mba', role: 'Agronome Expert', image: '/images/img-mosaic-1.jpg', height: 'tall' },
  { name: 'Marie Nkogo', role: 'Data Scientist IA', image: '/images/img-mosaic-2.jpg', height: 'normal' },
  { name: 'Paul Essonghe', role: 'Coordinateur Projet', image: '/images/img-mosaic-3.jpg', height: 'normal' },
  { name: 'Sophie Moubamba', role: 'Technicienne Agricole', image: '/images/img-mosaic-4.jpg', height: 'tall' },
  { name: 'Dr. Alain Ondo', role: 'Chercheur en Phytopathologie', image: '/images/img-mosaic-1.jpg', height: 'normal' },
  { name: 'Claire Biyoghe', role: 'Experte en Collecte de Données', image: '/images/img-mosaic-2.jpg', height: 'tall' },
]

export default function TeamExpertiseMosaic() {
  const wrapperRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    const wrapper = wrapperRef.current
    if (!wrapper) return

    const columns = wrapper.querySelectorAll('.mosaic-column')
    if (columns.length < 3) return

    const leftColSpeed = 150
    const centerColSpeed = 0
    const rightColSpeed = -150

    const leftCol = columns[0]
    const centerCol = columns[1]
    const rightCol = columns[2]

    const tl = gsap.timeline({
      scrollTrigger: {
        trigger: wrapper,
        start: 'top bottom',
        end: 'bottom top',
        scrub: true,
      },
    })

    tl.to(leftCol, { y: leftColSpeed, ease: 'none' }, 0)
    tl.to(centerCol, { y: centerColSpeed, ease: 'none' }, 0)
    tl.to(rightCol, { y: rightColSpeed, ease: 'none' }, 0)

    return () => {
      tl.kill()
    }
  }, [])

  // Distribute members across 3 columns
  const columns = [
    [teamMembers[0], teamMembers[3]],
    [teamMembers[1], teamMembers[4]],
    [teamMembers[2], teamMembers[5]],
  ]

  return (
    <div
      ref={wrapperRef}
      className="mosaic-wrapper flex gap-6 py-10 max-w-[1200px] mx-auto overflow-hidden"
    >
      {columns.map((col, colIndex) => (
        <div
          key={colIndex}
          className="mosaic-column flex-1 flex flex-col gap-6"
        >
          {col.map((member, i) => (
            <div
              key={i}
              className="mosaic-item rounded-2xl overflow-hidden relative group"
              style={{ background: '#1B3A2A' }}
            >
              <img
                src={member.image}
                alt={member.name}
                className="mosaic-img w-full h-auto block object-cover"
                loading="lazy"
              />
              <div
                className="mosaic-caption absolute bottom-0 left-0 w-full p-6"
                style={{
                  background: 'linear-gradient(to top, rgba(15, 40, 30, 0.95), transparent)',
                  color: '#F7F4F0',
                  transform: 'translateY(100%)',
                  transition: 'transform 0.4s cubic-bezier(0.16, 1, 0.3, 1)',
                }}
              >
                <h4 className="font-display text-xl m-0">{member.name}</h4>
                <p className="font-body text-sm opacity-80 mt-1">{member.role}</p>
              </div>
            </div>
          ))}
        </div>
      ))}

      <style>{`
        .mosaic-item:hover .mosaic-caption {
          transform: translateY(0) !important;
        }
        @media (max-width: 768px) {
          .mosaic-wrapper {
            flex-direction: column !important;
            gap: 16px !important;
          }
          .mosaic-column {
            flex-direction: row !important;
            overflow-x: auto !important;
            gap: 16px !important;
          }
          .mosaic-item {
            min-width: 280px !important;
            flex-shrink: 0 !important;
          }
        }
      `}</style>
    </div>
  )
}
