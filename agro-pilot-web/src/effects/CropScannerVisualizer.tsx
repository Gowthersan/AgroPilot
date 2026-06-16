import { useRef, useEffect } from 'react'

export default function CropScannerVisualizer() {
  const containerRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    const container = containerRef.current
    if (!container) return

    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add('is-scanning')
            observer.unobserve(entry.target)
          }
        })
      },
      { threshold: 0.5 }
    )

    observer.observe(container)
    return () => observer.disconnect()
  }, [])

  return (
    <div
      ref={containerRef}
      className="crop-scanner-container relative w-full max-w-[400px] aspect-square bg-deep-canopy rounded-full overflow-hidden mx-auto"
    >
      <div className="crop-scanner-visual relative w-full h-full flex items-center justify-center">
        <img
          src="/images/leaf-structure.png"
          alt="Structure de feuille"
          className="crop-leaf-source w-[85%] h-[85%] object-contain opacity-30"
          style={{
            filter: 'grayscale(80%) sepia(30%) hue-rotate(80deg) brightness(0.8)',
          }}
        />
        <div className="crop-scan-overlay absolute top-0 left-0 w-full h-full z-[2] overflow-hidden">
          <div
            className="crop-scan-line absolute left-[-10%] w-[120%] h-[3px] bg-warm-ochre"
            style={{
              boxShadow: '0 0 15px 4px rgba(201, 123, 73, 0.6)',
              top: '0%',
              opacity: 0,
            }}
          />
        </div>
      </div>
    </div>
  )
}
