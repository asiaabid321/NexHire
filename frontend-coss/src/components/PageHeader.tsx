import type { ReactNode } from 'react'

export default function PageHeader({ titre, description, action }: { titre: string; description?: string; action?: ReactNode }) {
  return (
    <div className="verre mb-4 flex flex-wrap items-start justify-between gap-3 rounded-2xl border bg-card p-5">
      <div>
        <h1 className="font-semibold text-2xl tracking-tight">{titre}</h1>
        {description && <p className="mt-1 text-muted-foreground text-sm">{description}</p>}
      </div>
      {action}
    </div>
  )
}
