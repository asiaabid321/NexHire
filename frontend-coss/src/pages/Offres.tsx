import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Briefcase, CheckCircle2, Clock, Plus, Search, Trash2, Users } from 'lucide-react'
import { AlertDialog, AlertDialogClose, AlertDialogDescription, AlertDialogFooter, AlertDialogHeader, AlertDialogPopup, AlertDialogTitle } from '@/components/ui/alert-dialog'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardPanel } from '@/components/ui/card'
import { Empty, EmptyDescription, EmptyHeader, EmptyMedia, EmptyTitle, EmptyContent } from '@/components/ui/empty'
import { Input } from '@/components/ui/input'
import { Skeleton } from '@/components/ui/skeleton'
import { StackBar, type Repartition } from '@/components/Charts'
import PageHeader from '@/components/PageHeader'
import { api, messageErreur } from '@/lib/api'
import { dateFr } from '@/lib/labels'
import { notify } from '@/lib/notify'

interface Offre { id: number; titre: string; description: string; criteres_valides: boolean; criteres: unknown; nb_candidatures: number; repartition: Repartition; created_at: string }

export default function Offres() {
  const nav = useNavigate()
  const [offres, setOffres] = useState<Offre[] | null>(null)
  const [q, setQ] = useState('')
  const [cible, setCible] = useState<Offre | null>(null)

  const charger = () => api.get('/offres').then((r) => setOffres(r.data))
  useEffect(() => { charger() }, [])

  const supprimer = async () => {
    if (!cible) return
    try { await api.delete(`/offres/${cible.id}`); notify.success('Offre supprimée'); setCible(null); charger() }
    catch (e) { notify.error(messageErreur(e)) }
  }
  const filtrees = (offres || []).filter((o) => (o.titre + o.description).toLowerCase().includes(q.toLowerCase()))
  const nouvelle = <Button render={<Link to="/offres/nouvelle" />}><Plus />Nouvelle offre</Button>

  return (
    <>
      <PageHeader titre="Offres d'emploi" description="Créez une offre, laissez l'IA extraire les critères, puis comparez vos candidats." action={nouvelle} />
      {offres && offres.length > 0 && (
        <div className="verre relative mb-4 max-w-sm rounded-lg border bg-card"><Search className="pointer-events-none absolute top-2.5 left-3 z-10 size-4 text-muted-foreground" /><Input className="*:pl-9" placeholder="Rechercher une offre…" value={q} onChange={(e) => setQ(e.target.value)} /></div>
      )}
      {!offres ? <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">{[0, 1, 2].map((i) => <Skeleton key={i} className="h-48" />)}</div>
        : offres.length === 0 ? (
          <Card className="verre"><Empty><EmptyHeader><EmptyMedia variant="icon"><Briefcase /></EmptyMedia><EmptyTitle>Aucune offre pour l'instant</EmptyTitle><EmptyDescription>Commencez par publier votre première offre d'emploi.</EmptyDescription></EmptyHeader><EmptyContent>{nouvelle}</EmptyContent></Empty></Card>
        ) : filtrees.length === 0 ? <p className="verre rounded-lg border bg-card p-4 text-muted-foreground text-sm">Aucune offre ne correspond à « {q} ».</p> : (
          <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
            {filtrees.map((o) => (
              <Card key={o.id} className="verre cursor-pointer transition-shadow hover:shadow-md" onClick={() => nav(`/offres/${o.id}`)}>
                <CardPanel className="grid gap-3 p-5">
                  <div className="flex items-start justify-between gap-2">
                    <h3 className="font-semibold">{o.titre}</h3>
                    <Button variant="ghost" size="icon-xs" aria-label="Supprimer" onClick={(e) => { e.stopPropagation(); setCible(o) }}><Trash2 /></Button>
                  </div>
                  <p className="line-clamp-2 text-muted-foreground text-sm">{o.description}</p>
                  <div className="flex flex-wrap gap-2">
                    {o.criteres_valides ? <Badge variant="success"><CheckCircle2 />Critères validés</Badge> : <Badge variant="warning"><Clock />{o.criteres ? 'Critères à valider' : 'Critères à extraire'}</Badge>}
                    <Badge variant="outline"><Users />{o.nb_candidatures} candidat{o.nb_candidatures > 1 ? 's' : ''}</Badge>
                  </div>
                  <StackBar rep={o.repartition} />
                  <span className="text-muted-foreground text-xs">Créée le {dateFr(o.created_at)}</span>
                </CardPanel>
              </Card>
            ))}
          </div>
        )}
      <AlertDialog open={!!cible} onOpenChange={(o) => { if (!o) setCible(null) }}>
        <AlertDialogPopup>
          <AlertDialogHeader><AlertDialogTitle>Supprimer cette offre ?</AlertDialogTitle><AlertDialogDescription>« {cible?.titre} » et ses {cible?.nb_candidatures} candidature(s) seront définitivement supprimées.</AlertDialogDescription></AlertDialogHeader>
          <AlertDialogFooter><AlertDialogClose render={<Button variant="outline" />}>Annuler</AlertDialogClose><Button variant="destructive" onClick={supprimer}>Supprimer</Button></AlertDialogFooter>
        </AlertDialogPopup>
      </AlertDialog>
    </>
  )
}
