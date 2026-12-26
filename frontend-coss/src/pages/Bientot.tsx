import { Link } from 'react-router-dom'
import { Button } from '@/components/ui/button'
import { Empty, EmptyContent, EmptyDescription, EmptyHeader, EmptyTitle } from '@/components/ui/empty'

export default function Bientot() {
  return (
    <div className="verre rounded-2xl border bg-card"><Empty><EmptyHeader><EmptyTitle>Page en cours de migration</EmptyTitle><EmptyDescription>Cette page sera reprise avec les composants coss ui à l'étape suivante.</EmptyDescription></EmptyHeader>
      <EmptyContent><Button variant="outline" render={<Link to="/tableau-de-bord" />}>Retour au tableau de bord</Button></EmptyContent></Empty></div>
  )
}
