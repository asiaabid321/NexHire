import { useNavigate } from 'react-router-dom'
import FormOffre from '@/components/FormOffre'
import PageHeader from '@/components/PageHeader'
import { api } from '@/lib/api'

export default function OffreNouvelle() {
  const nav = useNavigate()
  return (
    <>
      <PageHeader titre="Nouvelle offre" description="Décrivez le poste. Vous vérifierez ensuite les critères." />
      <FormOffre libelle="Créer l'offre" envoyer={async (c) => { const { data } = await api.post('/offres', c); nav(`/offres/${data.id}`) }} />
    </>
  )
}
