import { useState, type FormEvent } from 'react'
import { Button } from '@/components/ui/button'
import { Field, FieldLabel } from '@/components/ui/field'
import { Input } from '@/components/ui/input'
import { Textarea } from '@/components/ui/textarea'
import { messageErreur } from '@/lib/api'
import { notify } from '@/lib/notify'
import { PANNEAU } from '@/lib/ui'

export interface ChampsOffre { titre: string; description: string; competences: string; experience: string }

export default function FormOffre({ initial, libelle, envoyer }: { initial?: ChampsOffre; libelle: string; envoyer: (c: ChampsOffre) => Promise<void> }) {
  const [f, setF] = useState<ChampsOffre>(initial ?? { titre: '', description: '', competences: '', experience: '' })
  const [envoi, setEnvoi] = useState(false)
  const soumettre = async (e: FormEvent) => {
    e.preventDefault()
    setEnvoi(true)
    try { await envoyer(f) } catch (err) { notify.error(messageErreur(err)) }
    setEnvoi(false)
  }
  return (
    <form className={PANNEAU} onSubmit={soumettre}>
      <Field><FieldLabel>Titre du poste</FieldLabel><Input required minLength={2} maxLength={200} value={f.titre} onChange={(e) => setF({ ...f, titre: e.target.value })} /></Field>
      <Field><FieldLabel>Description</FieldLabel><Textarea required minLength={10} rows={7} value={f.description} onChange={(e) => setF({ ...f, description: e.target.value })} /></Field>
      <Field><FieldLabel>Compétences (séparées par des virgules)</FieldLabel><Input value={f.competences} onChange={(e) => setF({ ...f, competences: e.target.value })} /></Field>
      <Field><FieldLabel>Expérience demandée</FieldLabel><Input maxLength={100} placeholder="ex. 2 ans" value={f.experience} onChange={(e) => setF({ ...f, experience: e.target.value })} /></Field>
      <Button type="submit" className="justify-self-start" disabled={envoi}>{envoi ? 'Enregistrement…' : libelle}</Button>
    </form>
  )
}
