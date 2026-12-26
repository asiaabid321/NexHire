import { useEffect, useState, type ReactNode } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { ArrowRight, Briefcase, PhoneCall, Plus, Star, Users } from 'lucide-react'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardAction, CardHeader, CardPanel, CardTitle } from '@/components/ui/card'
import { Empty, EmptyDescription, EmptyHeader, EmptyTitle } from '@/components/ui/empty'
import { Skeleton } from '@/components/ui/skeleton'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import { Donut, Legend, StackBar, type Repartition } from '@/components/Charts'
import PageHeader from '@/components/PageHeader'
import { api } from '@/lib/api'
import { DECISIONS, NIVEAUX_COURTS, VARIANTES, dateFr, type Niveau } from '@/lib/labels'
import { useAuth } from '@/auth'

interface Data {
  nb_offres: number; nb_candidatures: number; niveaux: Repartition; decisions: Record<string, number>
  offres: { id: number; titre: string; created_at: string; nb_candidatures: number; repartition: Repartition }[]
  recents: { id: number; nom: string; offre_titre: string; matching?: { niveau_effectif: Niveau; score_global: number } }[]
}

function Stat({ icone, label, valeur }: { icone: ReactNode; label: string; valeur: number }) {
  return (
    <Card className="verre"><CardPanel className="grid gap-3 p-5">
      <div className="flex items-center gap-2 text-muted-foreground text-sm"><span className="grid size-7 place-items-center rounded-md bg-primary/10 text-primary">{icone}</span>{label}</div>
      <div className="font-semibold text-3xl tabular-nums tracking-tight">{valeur}</div>
    </CardPanel></Card>
  )
}

export default function Dashboard() {
  const { user } = useAuth()
  const nav = useNavigate()
  const [d, setD] = useState<Data | null>(null)
  useEffect(() => { api.get('/dashboard').then((r) => setD(r.data)) }, [])

  if (!d) return <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">{[0, 1, 2, 3].map((i) => <Skeleton key={i} className="h-28" />)}</div>
  const prenom = user?.nom.split(' ')[0]
  const nouvelle = <Button render={<Link to="/offres/nouvelle" />}><Plus />Nouvelle offre</Button>

  return (
    <>
      <PageHeader titre={`Bonjour ${prenom}`} description="Voici l'état de vos recrutements." action={nouvelle} />
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <Stat icone={<Briefcase className="size-4" />} label="Offres" valeur={d.nb_offres} />
        <Stat icone={<Users className="size-4" />} label="Candidatures" valeur={d.nb_candidatures} />
        <Stat icone={<Star className="size-4" />} label="Fortes correspondances" valeur={d.niveaux.forte || 0} />
        <Stat icone={<PhoneCall className="size-4" />} label="À contacter" valeur={d.decisions.a_contacter || 0} />
      </div>

      <div className="mt-4 grid gap-4 lg:grid-cols-2">
        <Card className="verre">
          <CardHeader><CardTitle>Niveaux de correspondance</CardTitle></CardHeader>
          <CardPanel className="flex flex-wrap items-center gap-8"><Donut rep={d.niveaux} /><div className="min-w-40 flex-1"><Legend rep={d.niveaux} /></div></CardPanel>
        </Card>
        <Card className="verre">
          <CardHeader><CardTitle>Décisions du recruteur</CardTitle></CardHeader>
          <CardPanel className="grid gap-5">
            {Object.entries(DECISIONS).map(([k, label]) => {
              const n = d.decisions[k] || 0
              const pct = d.nb_candidatures ? (100 * n) / d.nb_candidatures : 0
              return (
                <div key={k}>
                  <div className="mb-1.5 flex justify-between text-sm"><span className="font-medium">{label}</span><span className="text-muted-foreground tabular-nums">{n}</span></div>
                  <div className="h-2 overflow-hidden rounded-full bg-muted"><div className="h-full rounded-full bg-primary" style={{ width: `${pct}%`, opacity: k === 'a_contacter' ? 1 : 0.45 }} /></div>
                </div>
              )
            })}
          </CardPanel>
        </Card>
      </div>

      <div className="mt-4 grid grid-cols-1 gap-4 lg:grid-cols-[1.6fr_1fr]">
        <Card className="verre">
          <CardHeader><CardTitle>Offres</CardTitle><CardAction><Link to="/offres" className="inline-flex items-center gap-1 font-medium text-primary text-sm">Tout voir<ArrowRight className="size-3.5" /></Link></CardAction></CardHeader>
          {d.offres.length === 0 ? (
            <Empty><EmptyHeader><EmptyTitle>Aucune offre pour l'instant</EmptyTitle><EmptyDescription>Publiez votre première offre pour commencer.</EmptyDescription></EmptyHeader></Empty>
          ) : (
            <Table>
              <TableHeader><TableRow><TableHead>Offre</TableHead><TableHead>Candidats</TableHead><TableHead className="w-[34%]">Correspondance</TableHead></TableRow></TableHeader>
              <TableBody>{d.offres.slice(0, 6).map((o) => (
                <TableRow key={o.id} className="cursor-pointer" onClick={() => nav(`/offres/${o.id}`)}>
                  <TableCell><div className="font-medium">{o.titre}</div><div className="text-muted-foreground text-xs">{dateFr(o.created_at)}</div></TableCell>
                  <TableCell className="tabular-nums">{o.nb_candidatures}</TableCell>
                  <TableCell><StackBar rep={o.repartition} /></TableCell>
                </TableRow>))}</TableBody>
            </Table>
          )}
        </Card>
        <Card className="verre">
          <CardHeader><CardTitle>Derniers candidats</CardTitle></CardHeader>
          {d.recents.length === 0 ? (
            <Empty><EmptyHeader><EmptyDescription>Aucun CV importé.</EmptyDescription></EmptyHeader></Empty>
          ) : (
            <CardPanel className="grid p-0">{d.recents.map((c) => (
              <Link key={c.id} to={`/candidatures/${c.id}`} className="flex items-center justify-between gap-3 border-t px-6 py-3 hover:bg-accent/50">
                <div className="min-w-0"><div className="truncate font-medium text-sm">{c.nom}</div><div className="truncate text-muted-foreground text-xs">{c.offre_titre}</div></div>
                {c.matching ? <Badge variant={VARIANTES[c.matching.niveau_effectif]}>{NIVEAUX_COURTS[c.matching.niveau_effectif]} · {Math.round(c.matching.score_global)}%</Badge> : <Badge variant="outline">En attente</Badge>}
              </Link>))}</CardPanel>
          )}
        </Card>
      </div>
    </>
  )
}
