import { useState, type FormEvent } from 'react'
import PageHeader from '@/components/PageHeader'
import { Button } from '@/components/ui/button'
import { Field, FieldLabel } from '@/components/ui/field'
import { Input } from '@/components/ui/input'
import { api, messageErreur } from '@/lib/api'
import { notify } from '@/lib/notify'
import { PANNEAU } from '@/lib/ui'
import { useAuth } from '@/auth'

export default function Profil() {
  const { user } = useAuth()
  const [nom, setNom] = useState(user?.nom ?? '')
  const [entreprise, setEntreprise] = useState(user?.entreprise ?? '')
  const [ancien, setAncien] = useState('')
  const [nouveau, setNouveau] = useState('')

  const enregistrer = async (e: FormEvent) => {
    e.preventDefault()
    try { await api.put('/auth/me', { nom, entreprise: entreprise || null }); window.location.reload() }
    catch (err) { notify.error(messageErreur(err)) }
  }
  const changer = async (e: FormEvent) => {
    e.preventDefault()
    try { await api.put('/auth/password', { ancien, nouveau }); setAncien(''); setNouveau(''); notify.success('Mot de passe modifié') }
    catch (err) { notify.error(messageErreur(err)) }
  }

  return (
    <>
      <PageHeader titre="Mon profil" description={user?.email} />
      <div className="grid items-start gap-4 lg:grid-cols-2">
        <form className={PANNEAU} onSubmit={enregistrer}>
          <h2 className="font-semibold">Informations</h2>
          <Field><FieldLabel>Nom complet</FieldLabel><Input required minLength={2} maxLength={100} value={nom} onChange={(e) => setNom(e.target.value)} /></Field>
          <Field><FieldLabel>Entreprise</FieldLabel><Input value={entreprise} onChange={(e) => setEntreprise(e.target.value)} /></Field>
          <Button type="submit" className="justify-self-start">Enregistrer</Button>
        </form>
        <form className={PANNEAU} onSubmit={changer}>
          <h2 className="font-semibold">Mot de passe</h2>
          <Field><FieldLabel>Ancien mot de passe</FieldLabel><Input type="password" required value={ancien} onChange={(e) => setAncien(e.target.value)} /></Field>
          <Field><FieldLabel>Nouveau mot de passe</FieldLabel><Input type="password" required minLength={8} maxLength={72} value={nouveau} onChange={(e) => setNouveau(e.target.value)} /></Field>
          <Button type="submit" className="justify-self-start">Changer</Button>
        </form>
      </div>
    </>
  )
}
