import { useCallback, useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { Upload } from 'lucide-react'
import FormOffre from '@/components/FormOffre'
import PageHeader from '@/components/PageHeader'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Field, FieldLabel } from '@/components/ui/field'
import { Input } from '@/components/ui/input'
import { Textarea } from '@/components/ui/textarea'
import { api, messageErreur } from '@/lib/api'
import { NIVEAUX_COURTS, VARIANTES, type Niveau } from '@/lib/labels'
import { notify } from '@/lib/notify'
import { PANNEAU } from '@/lib/ui'

interface Criteres {
  competences_obligatoires: string[]; competences_souhaitees: string[]; technologies: string[]
  experience: { annees_min: number | null; description: string }; etudes: { niveau: string; description: string }
}
interface Offre { id: number; titre: string; description: string; competences: string | null; experience: string | null; criteres: Criteres | null; criteres_valides: boolean }
interface Candidat { id: number; nom: string; nom_fichier: string; matching: { score_global: number; niveau_effectif: Niveau; obsolete: boolean } | null }

const LISTES = [['competences_obligatoires', 'Compétences obligatoires'], ['competences_souhaitees', 'Compétences souhaitées'], ['technologies', 'Technologies']] as const
const VIDE: Criteres = { competences_obligatoires: [], competences_souhaitees: [], technologies: [], experience: { annees_min: null, description: '' }, etudes: { niveau: '', description: '' } }
const nettoyer = (l: string[]) => l.map((x) => x.trim()).filter(Boolean)

export default function OffreDetail() {
  const { id } = useParams()
  const [offre, setOffre] = useState<Offre | null>(null)
  const [crit, setCrit] = useState<Criteres>(VIDE)
  const [candidats, setCandidats] = useState<Candidat[]>([])
  const [edition, setEdition] = useState(false)
  const [occupe, setOccupe] = useState('')
  const [erreur, setErreur] = useState('')

  const recevoir = (o: Offre) => { setOffre(o); setCrit(o.criteres ?? VIDE) }
  const chargerCandidats = useCallback(() => api.get(`/offres/${id}/candidatures`).then((r) => setCandidats(r.data)), [id])
  useEffect(() => {
    api.get(`/offres/${id}`).then((r) => recevoir(r.data)).catch((e) => setErreur(messageErreur(e)))
    chargerCandidats().catch(() => {})
  }, [id, chargerCandidats])

  const faire = async (etat: string, action: () => Promise<unknown>) => {
    setOccupe(etat)
    try { await action() } catch (e) { notify.error(messageErreur(e)) }
    setOccupe('')
  }
  const analyser = () => faire('criteres', async () => recevoir((await api.post(`/offres/${id}/analyser`)).data))
  const valider = () => faire('validation', async () => {
    const corps = { ...crit, ...Object.fromEntries(LISTES.map(([k]) => [k, nettoyer(crit[k])])) }
    recevoir((await api.put(`/offres/${id}/criteres`, corps)).data)
    await chargerCandidats()
    notify.success('Critères validés')
  })
  const [survol, setSurvol] = useState(false)
  const importer = (liste: FileList | null) => {
    const fichiers = Array.from(liste ?? [])
    if (!fichiers.length || occupe) return
    faire('import', async () => {
      for (const fichier of fichiers) {
        const corps = new FormData()
        corps.append('fichier', fichier)
        try { await api.post(`/offres/${id}/candidatures`, corps) } catch (err) { notify.error(`${fichier.name} : ${messageErreur(err)}`) }
      }
      await chargerCandidats()
    })
  }
  const evaluer = () => faire('analyse', async () => {
    try {
      for (const c of candidats.filter((x) => !x.matching || x.matching.obsolete)) await api.post(`/candidatures/${c.id}/matching`)
    } finally { await chargerCandidats() }
  })

  if (erreur) return <p className={PANNEAU}>{erreur}</p>
  if (!offre) return <p className={PANNEAU}>Chargement…</p>
  const aAnalyser = candidats.filter((c) => !c.matching || c.matching.obsolete).length

  return (
    <div className="grid gap-4">
      <PageHeader titre={offre.titre} action={<Button variant="outline" onClick={() => setEdition(!edition)}>{edition ? 'Annuler' : "Modifier l'offre"}</Button>} />
      {edition ? (
        <FormOffre libelle="Enregistrer" initial={{ titre: offre.titre, description: offre.description, competences: offre.competences ?? '', experience: offre.experience ?? '' }}
          envoyer={async (c) => { recevoir((await api.put(`/offres/${id}`, c)).data); setEdition(false) }} />
      ) : <p className={`${PANNEAU} whitespace-pre-line text-sm`}>{offre.description}</p>}

      <section className={PANNEAU}>
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h2 className="font-semibold">Critères <Badge variant={offre.criteres_valides ? 'success' : 'warning'}>{offre.criteres_valides ? 'Validés' : 'À valider'}</Badge></h2>
          <Button variant="outline" size="sm" disabled={!!occupe} onClick={analyser}>{occupe === 'criteres' ? 'Extraction…' : "Extraire depuis l'offre"}</Button>
        </div>
        <div className="grid gap-4 md:grid-cols-3">
          {LISTES.map(([k, label]) => (
            <Field key={k}><FieldLabel>{label}</FieldLabel><Textarea rows={5} placeholder="Un par ligne" value={crit[k].join('\n')} onChange={(e) => setCrit({ ...crit, [k]: e.target.value.split('\n') })} /></Field>
          ))}
        </div>
        <div className="grid gap-4 md:grid-cols-2">
          <Field><FieldLabel>Années d'expérience minimum</FieldLabel><Input type="number" min={0} step={0.5} value={crit.experience.annees_min ?? ''} onChange={(e) => setCrit({ ...crit, experience: { ...crit.experience, annees_min: e.target.value === '' ? null : Number(e.target.value) } })} /></Field>
          <Field><FieldLabel>Niveau d'études</FieldLabel><Input value={crit.etudes.niveau} onChange={(e) => setCrit({ ...crit, etudes: { ...crit.etudes, niveau: e.target.value } })} /></Field>
        </div>
        <Button className="justify-self-start" disabled={!!occupe} onClick={valider}>Valider les critères</Button>
      </section>

      <section className={PANNEAU}>
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h2 className="font-semibold">Candidatures ({candidats.length})</h2>
          <Button size="sm" disabled={!!occupe || !offre.criteres_valides || !aAnalyser} onClick={evaluer}>{occupe === 'analyse' ? 'Analyse en cours…' : `Analyser (${aAnalyser})`}</Button>
        </div>
        <label
          onDragOver={(e) => { e.preventDefault(); setSurvol(true) }}
          onDragLeave={(e) => { if (!e.currentTarget.contains(e.relatedTarget as Node)) setSurvol(false) }}
          onDrop={(e) => { e.preventDefault(); setSurvol(false); importer(e.dataTransfer.files) }}
          className={`grid cursor-pointer justify-items-center gap-2 rounded-xl border-2 border-dashed px-4 py-8 text-center transition-colors focus-within:ring-2 focus-within:ring-ring ${survol ? 'border-primary bg-primary/15' : 'border-primary/40 bg-primary/5 hover:bg-primary/10'} ${occupe ? 'pointer-events-none opacity-60' : ''}`}
        >
          <span className="grid size-11 place-items-center rounded-full bg-primary text-primary-foreground"><Upload className="size-5" /></span>
          <b className="text-sm">{occupe === 'import' ? 'Import en cours…' : 'Glissez vos CV ici ou cliquez pour choisir'}</b>
          <span className="text-muted-foreground text-xs">PDF uniquement, 10 Mo maximum par fichier</span>
          <input type="file" accept="application/pdf" multiple className="sr-only" disabled={!!occupe}
            onChange={(e) => { importer(e.target.files); e.target.value = '' }} />
        </label>
        {candidats.map((c) => (
          <Link key={c.id} to={`/candidatures/${c.id}`} className="flex items-center justify-between gap-3 border-t pt-3">
            <span className="min-w-0"><b className="block truncate text-sm">{c.nom}</b><span className="block truncate text-muted-foreground text-xs">{c.nom_fichier}</span></span>
            {c.matching ? <Badge variant={VARIANTES[c.matching.niveau_effectif]}>{NIVEAUX_COURTS[c.matching.niveau_effectif]} · {Math.round(c.matching.score_global)}%{c.matching.obsolete ? ' (à refaire)' : ''}</Badge> : <Badge variant="outline">En attente</Badge>}
          </Link>
        ))}
      </section>
    </div>
  )
}
