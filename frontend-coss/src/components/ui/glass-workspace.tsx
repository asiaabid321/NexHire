import type { ReactNode } from 'react'

/** Fond illustré + surfaces en verre. Ajoutez la classe « verre » aux éléments à vitrer. */
export default function GlassWorkspace({ image = '/dashboard-bg.jpeg', className = '', children }: { image?: string; className?: string; children: ReactNode }) {
  return (
    <div className={`gw relative isolate ${className}`}>
      <style>{STYLES}</style>
      <div aria-hidden className="fixed inset-0 -z-10">
        <img src={image} alt="" className="size-full object-cover" />
        <div className="absolute inset-0 bg-background/30" />
      </div>
      {children}
    </div>
  )
}

// Hors des couches Tailwind : ces règles priment sur bg-card / bg-popover.
const STYLES = `
.gw { --flou: 8px; --opacite: 55%; --muted-foreground: color-mix(in srgb, var(--foreground) 88%, transparent); }
.gw .verre {
  background: color-mix(in srgb, var(--card) var(--opacite), transparent);
  backdrop-filter: blur(var(--flou)) saturate(1.2);
  -webkit-backdrop-filter: blur(var(--flou)) saturate(1.2);
  border-color: color-mix(in srgb, white 55%, transparent);
}
.dark .gw .verre { border-color: color-mix(in srgb, white 14%, transparent); }
@media (prefers-reduced-motion: no-preference) { .gw .verre { animation: gw-entree .45s ease-out backwards; } }
@keyframes gw-entree { from { opacity: 0; translate: 0 12px; } }
@supports not (backdrop-filter: blur(1px)) { .gw .verre { background: var(--card); } }
`
