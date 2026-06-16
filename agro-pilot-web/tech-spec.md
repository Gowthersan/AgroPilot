# Tech Spec - TerreFlow Landing Page

## Overview
Landing page institutionnelle pour AgriScan IA Gabon. Stack React + Vite + Tailwind CSS + shadcn/ui. Animations via GSAP.

---

## Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `react` | ^18.3.1 | UI framework |
| `react-dom` | ^18.3.1 | React DOM renderer |
| `gsap` | ^3.12.7 | Core animation engine (ScrollTrigger, ScrollToPlugin) |
| `tailwindcss` | ^3.4.19 | Utility-first CSS |
| `lucide-react` | ^0.400.0 | Icon library (Camera, Leaf, Map, BarChart3) |
| `imagesloaded` | ^5.0.0 | Image load detection for Masonry layout |
| `@types/imagesloaded` | ^5.0.6 | TypeScript types for imagesloaded |
| `clsx` | ^2.1.1 | Conditional classnames |
| `tailwind-merge` | ^2.6.0 | Merge Tailwind classes |

### DevDependencies
| Package | Version | Purpose |
|---------|---------|---------|
| `typescript` | ^5.6.3 | Type checking |
| `vite` | ^6.0.0 | Build tool |
| `@vitejs/plugin-react` | ^4.3.4 | React Vite plugin |
| `@types/react` | ^18.3.18 | React types |
| `@types/react-dom` | ^18.3.5 | React DOM types |
| `autoprefixer` | ^10.4.20 | CSS vendor prefixes |
| `postcss` | ^8.4.49 | CSS processing |

### Fonts (Google Fonts)
- **Playfair Display**: 400, 400i (serif headings)
- **Manrope**: 400, 500, 600, 700 (body + UI)

Loaded via `<link>` in `index.html` for optimal performance.

---

## Component Inventory

### Layout Components

| Component | Source | Notes |
|-----------|--------|-------|
| `Header` | Custom | Sticky navigation with blur backdrop. Smooth scroll to anchors via GSAP ScrollToPlugin. |
| `Footer` | Custom | Simple footer with links and copyright. |

### Section Components

| Component | Source | Notes |
|-----------|--------|-------|
| `HeroSection` | Custom | Full viewport, centered content. Integrates `CropScannerVisualizer`. |
| `ContextSection` | Custom | 40/60 asymmetric grid. Integrates `HarvestDataGrid` on the right. |
| `VisionSection` | Custom | Centered text + panoramic image with floating badge. |
| `FeaturesSection` | Custom | 4-card grid with hover lift effect. |
| `PathwaySection` | Custom | Dark background. Integrates `UserPathwaySequence`. |
| `EcosystemSection` | Custom | 3-column actor cards. |
| `InnovationSection` | Custom | Centered text + pulsing concentric circles animation. |
| `RoadmapSection` | Custom | Vertical timeline with 4 phases. |
| `TeamSection` | Custom | Dark background. Integrates `TeamExpertiseMosaic`. |
| `CTASection` | Custom | Call-to-action with prominent button. |

### Reusable Components

| Component | Source | Reuse |
|-----------|--------|-------|
| `SectionReveal` | Custom | Wrapper for scroll-triggered fade+slide entrance. Used by all sections. |
| `PillButton` | Custom | CTA buttons with border-radius 100px. Used in Header, Hero, CTA. |

### Core Effect Components

| Component | Source | Complexity |
|-----------|--------|------------|
| `CropScannerVisualizer` | Custom | Medium - CSS keyframe scan animation triggered by IntersectionObserver |
| `HarvestDataGrid` | Custom | Medium - CSS Grid with staggered background color transition on scroll |
| `UserPathwaySequence` | Custom | High - SVG stroke-dashoffset animation synced with GSAP ScrollTrigger + node activation |
| `TeamExpertiseMosaic` | Custom | High - 3-column parallax with GSAP ScrollTrigger scrub |

---

## Animation Implementation

| Animation | Library | Implementation Approach | Complexity |
|-----------|---------|------------------------|------------|
| **Smooth scroll (nav links)** | GSAP ScrollToPlugin | `gsap.to(window, { scrollTo: { y: target, offsetY: 80 }})` | Low |
| **Header backdrop blur on scroll** | CSS + JS | Toggle class on scroll > 50px. `backdrop-filter: blur(10px)` + opacity transition | Low |
| **Section text reveals** | GSAP ScrollTrigger | `gsap.from(el, { y: 40, opacity: 0, duration: 1.2, ease: "power3.out" })` triggered per element | Low |
| **Feature card hover lift** | CSS | `translateY(-8px)` + `box-shadow` transition on `:hover` | Low |
| **Innovation pulsing circles** | CSS keyframes | Concentric `div`s with `scale()` + `opacity` animation, staggered `animation-delay` | Low |
| **Roadmap line glow on scroll** | GSAP ScrollTrigger | Animate `opacity` and `background-color` of vertical connector line | Low |
| **Crop Scanner Visualizer** | CSS keyframes + IntersectionObserver | `scanReveal` keyframe moves scan line top-to-bottom. `is-scanning` class toggled by IO at threshold 0.5 | Medium |
| **Harvest Data Grid fill** | CSS transitions + IntersectionObserver | Staggered `transition-delay` per row (0s, 0.15s, 0.3s...). `is-active` class toggled by IO at threshold 0.3 | Medium |
| **Team Mosaic parallax** | GSAP ScrollTrigger | 3 `.to()` tweens on columns with different `y` values (150, 0, -150), scrubbed to scroll progress | High |
| **User Pathway Sequence** | GSAP ScrollTrigger + SVG | Animate `strokeDashoffset` from pathLength to 0. `onUpdate` checks progress thresholds to activate nodes | High |

---

## State & Logic

### Header Scroll State
- Track `scrollY > 50` to toggle `scrolled` class for backdrop blur.
- Implemented with a scroll event listener + `useState` in `Header` component.

### Active Navigation Section
- Determine which section is currently in viewport using IntersectionObserver (threshold 0.3).
- Highlight corresponding nav link. Managed in `Header` component.

### Animation Trigger States
- `CropScannerVisualizer`: IntersectionObserver (threshold 0.5) toggles `is-scanning` class once.
- `HarvestDataGrid`: IntersectionObserver (threshold 0.3) toggles `is-active` class once.
- All GSAP ScrollTrigger animations: auto-triggered by scroll position, no React state needed.

### Team Mosaic Height Calculation
- Use `imagesLoaded` library to wait for all mosaic images to load before initializing GSAP ScrollTrigger.
- Prevents incorrect parallax calculations due to dynamic image heights.

---

## Project Structure

```
/mnt/agents/output/app/
├── public/
│   └── images/               # Static image assets
├── src/
│   ├── components/
│   │   ├── Header.tsx
│   │   ├── Footer.tsx
│   │   ├── PillButton.tsx
│   │   └── SectionReveal.tsx
│   ├── sections/
│   │   ├── HeroSection.tsx
│   │   ├── ContextSection.tsx
│   │   ├── VisionSection.tsx
│   │   ├── FeaturesSection.tsx
│   │   ├── PathwaySection.tsx
│   │   ├── EcosystemSection.tsx
│   │   ├── InnovationSection.tsx
│   │   ├── RoadmapSection.tsx
│   │   ├── TeamSection.tsx
│   │   └── CTASection.tsx
│   ├── effects/
│   │   ├── CropScannerVisualizer.tsx
│   │   ├── HarvestDataGrid.tsx
│   │   ├── UserPathwaySequence.tsx
│   │   └── TeamExpertiseMosaic.tsx
│   ├── hooks/
│   │   └── useScrollSpy.ts
│   ├── App.tsx
│   ├── main.tsx
│   └── index.css
├── index.html
├── tailwind.config.js
├── postcss.config.js
├── tsconfig.json
├── vite.config.ts
└── package.json
```

---

## Tailwind Configuration

### Custom Theme Extensions

```js
// tailwind.config.js
{
  theme: {
    extend: {
      colors: {
        'deep-canopy': '#0F281E',
        'lush-green': '#2D5016',
        'warm-ochre': '#C97B49',
        'sun-bleached': '#F7F4F0',
        'light-sage': '#E3E9E0',
        'moss-green': '#4A6B36',
      },
      fontFamily: {
        'display': ['"Playfair Display"', 'serif'],
        'body': ['"Manrope"', 'sans-serif'],
      },
      borderRadius: {
        'card': '24px',
        'pill': '100px',
      },
      maxWidth: {
        'container': '1440px',
      },
    },
  },
}
```

---

## GSAP Setup

Register plugins at application entry point:

```ts
// main.tsx
import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import { ScrollToPlugin } from 'gsap/ScrollToPlugin';

gsap.registerPlugin(ScrollTrigger, ScrollToPlugin);
```

### ScrollTrigger Refresh
After all images are loaded (especially Team Mosaic), call `ScrollTrigger.refresh()` to recalculate positions.

---

## Responsive Breakpoints

| Breakpoint | Width | Layout Changes |
|------------|-------|----------------|
| Mobile | < 768px | Single column, stacked sections, hamburger menu, pathway vertical |
| Tablet | 768px - 1024px | 2-column grids, reduced spacing |
| Desktop | > 1024px | Full layout as designed, all parallax effects active |

The `HarvestDataGrid` switches from stacked layout to 5-column grid at `768px`.
The `TeamExpertiseMosaic` switches from single column to 3 columns at `768px`.
The `UserPathwaySequence` may switch to vertical layout on mobile.

---

## Performance Considerations

1. **Image optimization**: All images served as optimized JPEG/WebP. Hero video compressed to < 2MB.
2. **Lazy loading**: Images below the fold use `loading="lazy"`.
3. **GSAP cleanup**: All ScrollTrigger instances killed in component unmount via `useEffect` cleanup.
4. **will-change**: Applied sparingly to animated elements (`transform`, `opacity` only).
5. **Font loading**: `font-display: swap` for Google Fonts to prevent FOIT.
