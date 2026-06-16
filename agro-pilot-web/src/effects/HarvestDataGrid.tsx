import { useRef, useEffect } from 'react'

const dataRows = [
  {
    culture: 'Manioc',
    rendement: { value: '12.5', unit: 't/ha', trend: 'up', trendValue: '+8%' },
    pertes: { value: '35', unit: '%', trend: 'down', trendValue: '-12%' },
    accesExpert: { value: '1/500', unit: 'ratio', trend: 'down', trendValue: 'critique' },
    barWidth: '65%',
  },
  {
    culture: 'Tomate',
    rendement: { value: '18.2', unit: 't/ha', trend: 'up', trendValue: '+5%' },
    pertes: { value: '42', unit: '%', trend: 'down', trendValue: '-8%' },
    accesExpert: { value: '1/800', unit: 'ratio', trend: 'down', trendValue: 'critique' },
    barWidth: '45%',
  },
  {
    culture: 'Banane/Plantain',
    rendement: { value: '8.7', unit: 't/ha', trend: 'up', trendValue: '+3%' },
    pertes: { value: '28', unit: '%', trend: 'down', trendValue: '-15%' },
    accesExpert: { value: '1/350', unit: 'ratio', trend: 'down', trendValue: 'critique' },
    barWidth: '72%',
  },
  {
    culture: 'Maïs',
    rendement: { value: '3.2', unit: 't/ha', trend: 'up', trendValue: '+12%' },
    pertes: { value: '38', unit: '%', trend: 'down', trendValue: '-10%' },
    accesExpert: { value: '1/600', unit: 'ratio', trend: 'down', trendValue: 'critique' },
    barWidth: '58%',
  },
  {
    culture: 'Cacao',
    rendement: { value: '450', unit: 'kg/ha', trend: 'up', trendValue: '+6%' },
    pertes: { value: '25', unit: '%', trend: 'down', trendValue: '-18%' },
    accesExpert: { value: '1/420', unit: 'ratio', trend: 'down', trendValue: 'critique' },
    barWidth: '80%',
  },
]

export default function HarvestDataGrid() {
  const gridRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    const grid = gridRef.current
    if (!grid) return

    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add('is-active')
            observer.unobserve(entry.target)
          }
        })
      },
      { threshold: 0.3 }
    )

    observer.observe(grid)
    return () => observer.disconnect()
  }, [])

  return (
    <div ref={gridRef} className="agri-data-grid" style={{ display: 'grid', gap: '2px', background: '#0F281E', border: '2px solid #0F281E', fontFamily: "'Manrope', sans-serif", fontSize: '15px' }}>
      {/* Header - hidden on mobile */}
      <div className="agri-grid-header hidden md:contents">
        <div className="agri-header-cell" style={{ background: '#F7F4F0', padding: '1.25rem 1.5rem', fontWeight: 600, letterSpacing: '0.5px', textTransform: 'uppercase', fontSize: '0.85rem' }}>
          Culture
        </div>
        <div className="agri-header-cell" style={{ background: '#F7F4F0', padding: '1.25rem 1.5rem', fontWeight: 600, letterSpacing: '0.5px', textTransform: 'uppercase', fontSize: '0.85rem' }}>
          Rendement
        </div>
        <div className="agri-header-cell" style={{ background: '#F7F4F0', padding: '1.25rem 1.5rem', fontWeight: 600, letterSpacing: '0.5px', textTransform: 'uppercase', fontSize: '0.85rem' }}>
          Pertes
        </div>
        <div className="agri-header-cell" style={{ background: '#F7F4F0', padding: '1.25rem 1.5rem', fontWeight: 600, letterSpacing: '0.5px', textTransform: 'uppercase', fontSize: '0.85rem' }}>
          Accès Expert
        </div>
        <div className="agri-header-cell" style={{ background: '#F7F4F0', padding: '1.25rem 1.5rem', fontWeight: 600, letterSpacing: '0.5px', textTransform: 'uppercase', fontSize: '0.85rem' }}>
          Potentiel IA
        </div>
      </div>

      {/* Rows */}
      {dataRows.map((row, i) => (
        <div key={i} className="agri-grid-row" style={{ display: 'contents' }}>
          <div
            className="agri-cell"
            data-label="Culture"
            style={{
              background: '#FFFFFF',
              padding: '1.5rem',
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'center',
              position: 'relative',
            }}
          >
            <span className="agri-metric" style={{ fontSize: '1.1rem', fontWeight: 500, fontFamily: "'Manrope', sans-serif", color: '#0F281E' }}>
              {row.culture}
            </span>
          </div>

          <div
            className="agri-cell agri-cell--metric"
            data-label="Rendement"
            style={{
              background: '#FFFFFF',
              padding: '1.5rem',
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'center',
              position: 'relative',
            }}
          >
            <span className="agri-metric" style={{ fontSize: '1.75rem', fontWeight: 400, letterSpacing: '-1px', fontFamily: "'Playfair Display', serif", color: '#0F281E' }}>
              {row.rendement.value}
            </span>
            <span className="agri-trend agri-trend--up" style={{ fontSize: '0.85rem', marginTop: '0.25rem', fontWeight: 500, color: '#2D5016' }}>
              {row.rendement.unit} &middot; {row.rendement.trendValue}
            </span>
          </div>

          <div
            className="agri-cell agri-cell--metric"
            data-label="Pertes"
            style={{
              background: '#FFFFFF',
              padding: '1.5rem',
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'center',
              position: 'relative',
            }}
          >
            <span className="agri-metric" style={{ fontSize: '1.75rem', fontWeight: 400, letterSpacing: '-1px', fontFamily: "'Playfair Display', serif", color: '#0F281E' }}>
              {row.pertes.value}%
            </span>
            <span className="agri-trend agri-trend--down" style={{ fontSize: '0.85rem', marginTop: '0.25rem', fontWeight: 500, color: '#C97B49' }}>
              {row.pertes.trendValue}
            </span>
          </div>

          <div
            className="agri-cell agri-cell--metric"
            data-label="Accès Expert"
            style={{
              background: '#FFFFFF',
              padding: '1.5rem',
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'center',
              position: 'relative',
            }}
          >
            <span className="agri-metric" style={{ fontSize: '1.75rem', fontWeight: 400, letterSpacing: '-1px', fontFamily: "'Playfair Display', serif", color: '#0F281E' }}>
              {row.accesExpert.value}
            </span>
            <span className="agri-trend agri-trend--down" style={{ fontSize: '0.85rem', marginTop: '0.25rem', fontWeight: 500, color: '#C97B49' }}>
              {row.accesExpert.trendValue}
            </span>
          </div>

          <div
            className="agri-cell agri-cell--yield"
            data-label="Potentiel IA"
            style={{
              background: '#FFFFFF',
              padding: '1.5rem',
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'center',
              position: 'relative',
            }}
          >
            <span className="font-body text-sm text-moss-green mb-2">Amélioration potentielle</span>
            <span className="agri-yield-track" style={{ width: '100%', height: '6px', background: '#E3E9E0', borderRadius: '100px', overflow: 'hidden', marginTop: '0.75rem' }}>
              <span
                className="agri-yield-bar"
                style={{
                  width: '0%',
                  height: '100%',
                  background: '#C97B49',
                  borderRadius: '100px',
                  display: 'block',
                  '--target-width': row.barWidth,
                } as React.CSSProperties}
              />
            </span>
          </div>
        </div>
      ))}

      <style>{`
        @media (min-width: 768px) {
          .agri-data-grid {
            grid-template-columns: 2fr 1fr 1fr 1fr 1.5fr !important;
          }
          .agri-grid-header {
            display: contents !important;
          }
          .agri-cell::before {
            display: none !important;
          }
        }
        @media (max-width: 767px) {
          .agri-grid-header {
            display: none !important;
          }
          .agri-grid-row {
            display: grid !important;
            grid-template-columns: 1fr 1fr !important;
            gap: 2px !important;
            margin-bottom: 2px !important;
          }
          .agri-cell::before {
            content: attr(data-label);
            font-size: 0.75rem;
            text-transform: uppercase;
            letter-spacing: 1px;
            margin-bottom: 0.5rem;
            color: #4A6B36;
            font-weight: 600;
            display: block;
          }
        }
      `}</style>
    </div>
  )
}
