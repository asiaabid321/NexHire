import { useEffect, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import PageHeader from '@/components/PageHeader'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Dialog, DialogHeader, DialogPopup, DialogTitle } from '@/components/ui/dialog'
import { Textarea } from '@/components/ui/textarea'
import { api, messageErreur } from '@/lib/api'
import { DECISIONS, NIVEAUX_COURTS, VARIANTES, type Niveau } from '@/lib/labels'
import { notify } from '@/lib/notify'
import { PANNEAU } from '@/lib/ui'

interface Evaluation { id: string; critere: string; statut: 'satisfait' | 'partiel' | 'non_satisfait'; preuves: { texte: string; verifiee: boolean }[]; justification: string }
interface Candidature {
  id: number; offre_id: number; offre_titre: string; nom: string; email: string | null; telephone: string | null
  decision: string; note_recruteur: string | null; profil: { resume?: string; technologies?: string[]; annees_experience?: number }
  matching: null | { score_global: number; niveau_effectif: Niveau; appreciation: string | null; obsolete: boolean; resume: string; evaluations: Evaluation[] }
}
const STATUTS = { satisfait: ['Satisfait', 'success'], partiel: ['Partiel', 'warning'], non_satisfait: ['Non satisfait', 'error'] } as const

export default function CandidatureDetail() {
  const { id } = useParams()
  const nav = useNavigate()
  const [c, setC] = useState<Candidature | null>(null)
  const [note, setNote] = useState('')
  const [erreur, setErreur] = useState('')
  const [occupe, setOccupe] = useState(false)
  const [confirmer, setConfirmer] = useState(false)
  const [cv, setCv] = useState('')
  useEffect(() => () => { if (cv) URL.revokeObjectURL(cv) }, [cv])
  const recevoir = (d: Candidature) => { setC(d); setNote(d.note_recruteur ?? '') }
  useEffect(() => { api.get(`/candidatures/${id}`).then((r) => recevoir(r.data)).catch((e) => setErreur(messageErreur(e))) }, [id])

  const faire = async (action: () => Promise<unknown>) => {
    setOccupe(true)
    try { await action() } catch (e) { notify.error(messageErreur(e)) }
    setOccupe(false)
  }
  if (erreur) return <p className={PANNEAU}>{erreur}</p>
  if (!c) return <p className={PANNEAU}>Chargement…</p>

  const decider = (decision: string) => faire(async () => { recevoir((await api.put(`/candidatures/${id}/decision`, { decision, note_recruteur: note })).data); notify.success('Décision enregistrée') })
  const voirCv = () => faire(async () => {
    const { data } = await api.get(`/candidatures/${id}/fichier`, { responseType: 'blob' })
    setCv(URL.createObjectURL(data))
  })
  const m = c.matching

  return (
    <div className="grid gap-4">
      <Dialog open={!!cv} onOpenChange={(ouvert) => { if (!ouvert) setCv('') }}>
        <DialogPopup className="h-[90svh] max-w-4xl">
          <DialogHeader><DialogTitle>CV de {c.nom}</DialogTitle></DialogHeader>
          <div className="min-h-0 flex-1 px-4 pb-4">
            <iframe src={cv} title={`CV de ${c.nom}`} className="size-full rounded-lg border" />
          </div>
        </DialogPopup>
      </Dialog>
      <PageHeader titre={c.nom} description={[c.offre_titre, c.email, c.telephone].filter(Boolean).join(' · ')}
        action={<div className="flex gap-2"><Button variant="outline" render={<Link to={`/offres/${c.offre_id}`} />}>Retour à l'offre</Button><Button variant="outline" disabled={occupe} onClick={voirCv}>Voir le CV</Button></div>} />

      <section className={PANNEAU}>
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h2 className="font-semibold">Correspondance {m && <Badge variant={VARIANTES[m.niveau_effectif]}>{NIVEAUX_COURTS[m.niveau_effectif]} · {Math.round(m.score_global)}%</Badge>}</h2>
          <Button size="sm" disabled={occupe} onClick={() => faire(async () => recevoir((await api.post(`/candidatures/${id}/matching`)).data))}>{m ? "Relancer l'analyse" : 'Analyser'}</Button>
        </div>
        {m?.obsolete && <p className="text-sm text-warning-foreground">Les critères ont changé : relancez l'analyse.</p>}
        {m && <p className="text-sm">{m.resume}</p>}
        {m && (
          <label className="flex flex-wrap items-center gap-2 text-sm">Votre appréciation
            <select className="rounded-md border bg-background px-2 py-1" value={m.appreciation ?? ''} disabled={occupe}
              onChange={(e) => faire(async () => recevoir((await api.put(`/candidatures/${id}/appreciation`, { appreciation: e.target.value || null })).data))}>
              <option value="">Celle du calcul</option><option value="forte">Forte</option><option value="moyenne">Moyenne</option><option value="faible">Faible</option>
            </select>
          </label>
        )}
        {m?.evaluations.map((ev) => (
          <div key={ev.id} className="border-t pt-3 text-sm">
            <div className="flex items-start justify-between gap-2"><b>{ev.critere}</b><Badge variant={STATUTS[ev.statut][1]}>{STATUTS[ev.statut][0]}</Badge></div>
            <p className="text-muted-foreground">{ev.justification}</p>
            {ev.preuves.map((p, i) => <blockquote key={i} className="mt-1 border-primary border-l-2 pl-2">{p.texte}{!p.verifiee && <span className="text-muted-foreground"> (extrait non retrouvé dans le CV)</span>}</blockquote>)}
          </div>
        ))}
      </section>

      <section className={PANNEAU}>
        <h2 className="font-semibold">Votre décision</h2>
        <Textarea rows={3} placeholder="Note personnelle" value={note} onChange={(e) => setNote(e.target.value)} />
        <div className="flex flex-wrap gap-2">
          {Object.entries(DECISIONS).map(([k, label]) => <Button key={k} variant={c.decision === k ? 'default' : 'outline'} disabled={occupe} onClick={() => decider(k)}>{label}</Button>)}
        </div>
      </section>

      <section className={PANNEAU}>
        <h2 className="font-semibold">Profil</h2>
        {c.profil.resume && <p className="text-sm">{c.profil.resume}</p>}
        <p className="text-sm">{c.profil.annees_experience ?? 0} an(s) d'expérience</p>
        <div className="flex flex-wrap gap-2">{c.profil.technologies?.map((t) => <Badge key={t} variant="outline">{t}</Badge>)}</div>
        <Button variant="destructive" size="sm" className="justify-self-start" disabled={occupe}
          onClick={() => confirmer ? faire(async () => { await api.delete(`/candidatures/${id}`); nav(`/offres/${c.offre_id}`) }) : setConfirmer(true)}>
          {confirmer ? 'Confirmer la suppression' : 'Supprimer la candidature'}
        </Button>
      </section>
    </div>
  )
}
