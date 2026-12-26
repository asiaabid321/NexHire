import { COULEURS, NIVEAUX_COURTS, type Niveau } from '@/lib/labels'

const ORDRE: Niveau[] = ['forte', 'moyenne', 'faible', 'non_analyse']
export type Repartition = Partial<Record<Niveau, number>>
const total = (rep?: Repartition) => ORDRE.reduce((s, k) => s + (rep?.[k] || 0), 0)

export function StackBar({ rep }: { rep?: Repartition }) {
  const t = total(rep)
  return (
    <div className="flex h-2 w-full overflow-hidden rounded-full bg-muted" title={ORDRE.map((k) => `${NIVEAUX_COURTS[k]} : ${rep?.[k] || 0}`).join(' · ')}>
      {t > 0 && ORDRE.map((k) => (rep?.[k] || 0) > 0 && <span key={k} style={{ width: `${(100 * (rep?.[k] || 0)) / t}%`, background: COULEURS[k] }} />)}
    </div>
  )
}

export function Legend({ rep }: { rep?: Repartition }) {
  return (
    <ul className="grid gap-2 text-sm">
      {ORDRE.map((k) => (
        <li key={k} className="flex items-center gap-2">
          <i className="size-2.5 rounded-full" style={{ background: COULEURS[k] }} />
          <span className="text-muted-foreground">{NIVEAUX_COURTS[k]}</span>
          <b className="ml-auto font-medium tabular-nums">{rep?.[k] || 0}</b>
        </li>
      ))}
    </ul>
  )
}

export function Donut({ rep, size = 150 }: { rep?: Repartition; size?: number }) {
  const t = total(rep)
  let cumul = 0
  return (
    <div className="relative shrink-0" style={{ width: size, height: size }}>
      <svg viewBox="0 0 36 36" width={size} height={size} className="-rotate-90">
        <circle cx="18" cy="18" r="15.9155" fill="none" className="stroke-muted" strokeWidth="4" />
        {t > 0 && ORDRE.map((k) => {
          const part = (100 * (rep?.[k] || 0)) / t
          if (!part) return null
          const el = <circle key={k} cx="18" cy="18" r="15.9155" fill="none" stroke={COULEURS[k]} strokeWidth="4" strokeDasharray={`${Math.max(part - 0.6, 0.1)} ${100 - part + 0.6}`} strokeDashoffset={-cumul} />
          cumul += part
          return el
        })}
      </svg>
      <div className="absolute inset-0 grid place-content-center text-center">
        <span className="font-semibold text-2xl tabular-nums">{t}</span>
        <span className="text-muted-foreground text-xs">candidature{t > 1 ? 's' : ''}</span>
      </div>
    </div>
  )
}
