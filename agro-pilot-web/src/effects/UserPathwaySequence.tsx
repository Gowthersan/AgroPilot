import { useRef, useEffect } from 'react'
import gsap from 'gsap'

const steps = [
  { label: 'Ouvrir l\'app', position: 0 },
  { label: 'Photographier la plante', position: 33 },
  { label: 'Recevoir l\'analyse', position: 66 },
  { label: 'Appliquer le conseil', position: 100 },
]

export default function UserPathwaySequence() {
  const wrapperRef = useRef<HTMLDivElement>(null)
  const pathRef = useRef<SVGPathElement>(null)

  useEffect(() => {
    const pathElement = pathRef.current
    const wrapper = wrapperRef.current
    if (!pathElement || !wrapper) return

    const nodes = wrapper.querySelectorAll('.pathway-node')
    if (nodes.length < 4) return

    const pathLength = pathElement.getTotalLength()
    pathElement.style.strokeDasharray = `${pathLength}`
    pathElement.style.strokeDashoffset = `${pathLength}`

    // Activate first node immediately
    nodes[0].classList.add('is-active')

    const tl = gsap.timeline({
      scrollTrigger: {
        trigger: wrapper,
        start: 'top center',
        end: 'bottom center',
        scrub: true,
        onUpdate: (self) => {
          if (self.progress > 0.2) nodes[1].classList.add('is-active')
          if (self.progress > 0.5) nodes[2].classList.add('is-active')
          if (self.progress > 0.8) nodes[3].classList.add('is-active')
        },
      },
    })

    tl.to(pathElement, {
      strokeDashoffset: 0,
      duration: 1,
      ease: 'none',
    })

    return () => {
      tl.kill()
    }
  }, [])

  return (
    <div
      ref={wrapperRef}
      className="pathway-wrapper relative w-full max-w-[1000px] mx-auto py-[100px] h-[400px]"
    >
      {/* SVG Line */}
      <div className="pathway-track absolute top-1/2 left-0 w-full h-[200px]" style={{ transform: 'translateY(-50%)', zIndex: 0 }}>
        <svg
          className="pathway-line-svg w-full h-full block"
          viewBox="0 0 1000 200"
          preserveAspectRatio="none"
          style={{ overflow: 'visible' }}
        >
          <path
            ref={pathRef}
            className="pathway-line"
            d="M 0 100 Q 250 100 500 100 T 1000 100"
            stroke="#C97B49"
            strokeWidth="3"
            fill="none"
            strokeLinecap="round"
          />
        </svg>
      </div>

      {/* Nodes */}
      {steps.map((step, i) => (
        <div
          key={i}
          className="pathway-node absolute"
          style={{
            top: '50%',
            left: `${step.position}%`,
            transform: 'translate(-50%, -50%)',
            zIndex: 1,
            textAlign: 'center',
          }}
        >
          <div
            className="pathway-dot relative w-6 h-6 bg-deep-canopy border-[3px] border-warm-ochre rounded-full mx-auto"
            style={{ transition: 'transform 0.5s cubic-bezier(0.16, 1, 0.3, 1)' }}
          >
            <span
              className="absolute top-1/2 left-1/2 w-2 h-2 bg-warm-ochre rounded-full"
              style={{
                transform: 'translate(-50%, -50%) scale(0)',
                transition: 'transform 0.5s cubic-bezier(0.16, 1, 0.3, 1)',
              }}
            />
          </div>
          <div
            className="pathway-label mt-6 font-body text-base text-sun-bleached"
            style={{ opacity: 0.6, transition: 'opacity 0.5s ease, font-weight 0.3s ease' }}
          >
            {step.label}
          </div>
        </div>
      ))}

      {/* Mobile: vertical layout */}
      <style>{`
        @media (max-width: 768px) {
          .pathway-wrapper {
            height: auto !important;
            padding: 40px 0 !important;
          }
          .pathway-track {
            display: none !important;
          }
          .pathway-node {
            position: relative !important;
            top: auto !important;
            left: auto !important;
            transform: none !important;
            display: flex !important;
            align-items: center !important;
            gap: 20px !important;
            text-align: left !important;
            margin-bottom: 32px !important;
            padding-left: 20px !important;
            border-left: 3px solid #C97B49 !important;
          }
          .pathway-dot {
            margin: 0 !important;
            flex-shrink: 0 !important;
          }
          .pathway-label {
            margin-top: 0 !important;
          }
        }
      `}</style>
    </div>
  )
}
