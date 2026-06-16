import { cn } from '@/lib/utils'

interface PillButtonProps {
  children: React.ReactNode
  variant?: 'filled' | 'outlined' | 'ochre'
  onClick?: (e?: React.MouseEvent) => void
  className?: string
  href?: string
}

export default function PillButton({ children, variant = 'filled', onClick, className, href }: PillButtonProps) {
  const baseClasses = 'inline-flex items-center justify-center px-8 py-3.5 rounded-pill font-body text-sm font-medium tracking-wide transition-all duration-300 cursor-pointer'

  const variantClasses = {
    filled: 'bg-lush-green text-white hover:bg-deep-canopy',
    outlined: 'border border-deep-canopy text-deep-canopy bg-transparent hover:bg-deep-canopy hover:text-white',
    ochre: 'bg-warm-ochre text-white hover:bg-[#B56A3B]',
  }

  const classes = cn(baseClasses, variantClasses[variant], className)

  if (href) {
    return (
      <a href={href} className={classes} onClick={onClick}>
        {children}
      </a>
    )
  }

  return (
    <button className={classes} onClick={onClick}>
      {children}
    </button>
  )
}
