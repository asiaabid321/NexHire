import { useState, type FormEvent } from 'react'
import { Link } from 'react-router-dom'
import AuthLayout from '@/components/AuthLayout'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { Button } from '@/components/ui/button'
import { Field, FieldLabel } from '@/components/ui/field'
import { Input } from '@/components/ui/input'
import { messageErreur } from '@/lib/api'
import { useAuth } from '@/auth'

export default function Login() {
  const { login } = useAuth()
  const [email, setEmail] = useState('')
  const [mdp, setMdp] = useState('')
  const [erreur, setErreur] = useState('')
  const [envoi, setEnvoi] = useState(false)

  const soumettre = async (e: FormEvent) => {
    e.preventDefault()
    setErreur(''); setEnvoi(true)
    try { await login(email.trim(), mdp) } catch (err) { setErreur(messageErreur(err)); setEnvoi(false) }
  }

  return (
    <AuthLayout>
      <div><h1 className="font-semibold text-xl">Connexion</h1><p className="mt-1 text-muted-foreground text-sm">Accédez à votre espace recruteur.</p></div>
      <form className="grid gap-4" onSubmit={soumettre}>
        {erreur && <Alert variant="error"><AlertDescription>{erreur}</AlertDescription></Alert>}
        <Field><FieldLabel>Email</FieldLabel><Input type="email" required autoFocus value={email} onChange={(e) => setEmail(e.target.value)} placeholder="vous@entreprise.com" /></Field>
        <Field><FieldLabel>Mot de passe</FieldLabel><Input type="password" required value={mdp} onChange={(e) => setMdp(e.target.value)} /></Field>
        <Button type="submit" disabled={envoi}>{envoi ? 'Connexion…' : 'Se connecter'}</Button>
      </form>
      <p className="text-muted-foreground text-sm">Pas encore de compte ? <Link to="/register" className="font-medium text-primary hover:underline">Créer un compte</Link></p>
    </AuthLayout>
  )
}
