import { useState, type FormEvent } from 'react'
import { Link } from 'react-router-dom'
import AuthLayout from '@/components/AuthLayout'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { Button } from '@/components/ui/button'
import { Field, FieldLabel } from '@/components/ui/field'
import { Input } from '@/components/ui/input'
import { messageErreur } from '@/lib/api'
import { useAuth } from '@/auth'

type Champs = { nom: string; email: string; entreprise: string; mot_de_passe: string; confirmation: string }
const CHAMPS: [keyof Champs, string, string][] = [
  ['nom', 'Nom complet', 'text'], ['email', 'Email', 'email'], ['entreprise', 'Entreprise (facultatif)', 'text'],
  ['mot_de_passe', 'Mot de passe', 'password'], ['confirmation', 'Confirmer le mot de passe', 'password'],
]

export default function Register() {
  const { register } = useAuth()
  const [f, setF] = useState<Champs>({ nom: '', email: '', entreprise: '', mot_de_passe: '', confirmation: '' })
  const [erreur, setErreur] = useState('')
  const [envoi, setEnvoi] = useState(false)

  const soumettre = async (e: FormEvent) => {
    e.preventDefault()
    if (f.mot_de_passe !== f.confirmation) return setErreur('Les mots de passe ne correspondent pas')
    setErreur(''); setEnvoi(true)
    try { await register({ nom: f.nom.trim(), email: f.email.trim(), entreprise: f.entreprise.trim() || null, mot_de_passe: f.mot_de_passe }) }
    catch (err) { setErreur(messageErreur(err)); setEnvoi(false) }
  }

  return (
    <AuthLayout>
      <div><h1 className="font-semibold text-xl">Créer un compte</h1><p className="mt-1 text-muted-foreground text-sm">Quelques secondes suffisent.</p></div>
      <form className="grid gap-4" onSubmit={soumettre}>
        {erreur && <Alert variant="error"><AlertDescription>{erreur}</AlertDescription></Alert>}
        {CHAMPS.map(([k, label, type]) => (
          <Field key={k}><FieldLabel>{label}</FieldLabel><Input type={type} required={k !== 'entreprise'} value={f[k]} onChange={(e) => setF({ ...f, [k]: e.target.value })} /></Field>
        ))}
        <Button type="submit" disabled={envoi}>{envoi ? 'Création…' : 'Créer mon compte'}</Button>
      </form>
      <p className="text-muted-foreground text-sm">Déjà inscrit ? <Link to="/login" className="font-medium text-primary hover:underline">Se connecter</Link></p>
    </AuthLayout>
  )
}
