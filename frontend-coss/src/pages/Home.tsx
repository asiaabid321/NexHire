import { Link } from 'react-router-dom'
import { ArrowRight, FileCheck2, ScanSearch, UserCheck } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { useAuth } from '@/auth'

const ETAPES = [
  ["Publiez l'offre", 'Décrivez le poste et listez les critères : indispensables ou souhaités.'],
  ['Déposez les CV', "Chaque candidature est comparée aux critères de l'offre, un par un."],
  ['Examinez les preuves', "Pour chaque critère, l'extrait du CV qui le justifie. Vous décidez."],
]

export default function Home() {
  const { user } = useAuth()
  const espace = user ? <Button render={<Link to="/tableau-de-bord" />}>Mon espace<ArrowRight /></Button> : null
  return (
    <div className="min-h-svh bg-background">
      <header className="sticky top-0 z-20 border-b bg-background/70 backdrop-blur-lg"><div className="mx-auto flex max-w-6xl items-center justify-between px-6 py-4">
        <Link to="/" className="flex items-center gap-2 font-semibold"><span className="grid size-8 place-items-center rounded-lg bg-primary text-primary-foreground"><ScanSearch className="size-4.5" /></span>NexHire</Link>
        {espace ?? <div className="flex gap-2"><Button variant="ghost" render={<Link to="/login" />}>Se connecter</Button><Button render={<Link to="/register" />}>Créer un compte</Button></div>}
      </div></header>
      <section className="mx-auto grid max-w-6xl items-center gap-10 px-6 py-14 md:grid-cols-2 md:py-20">
        <div>
          <p className="mb-3 font-medium text-primary text-sm">Analyse de candidatures assistée par IA</p>
          <h1 className="max-w-lg font-semibold text-4xl leading-tight tracking-tight sm:text-5xl">Chaque critère vérifié, chaque preuve sous vos yeux.</h1>
          <p className="mt-5 max-w-md text-muted-foreground">NexHire compare les CV aux critères de votre offre et cite l'extrait qui justifie chaque réponse. L'IA prépare l'analyse, la décision reste la vôtre.</p>
          <div className="mt-8 flex flex-wrap gap-3">{espace ?? <><Button size="lg" render={<Link to="/register" />}>Créer un compte<ArrowRight /></Button><Button size="lg" variant="outline" render={<Link to="/login" />}>Se connecter</Button></>}</div>
        </div>
        <img src="/dashboard-bg.jpeg" alt="Recruteur examinant des profils de candidats sur une tablette" className="aspect-[4/3] w-full rounded-2xl border object-cover shadow-sm" />
      </section>
      <section className="border-y bg-muted/40">
        <div className="mx-auto grid max-w-6xl gap-6 px-6 py-8 sm:grid-cols-2">
          <div className="flex gap-3"><FileCheck2 className="mt-0.5 size-5 text-primary" /><div><b className="text-sm">Preuves citées</b><p className="text-muted-foreground text-sm">Extrait du CV à l'appui de chaque critère.</p></div></div>
          <div className="flex gap-3"><UserCheck className="mt-0.5 size-5 text-primary" /><div><b className="text-sm">Décision humaine</b><p className="text-muted-foreground text-sm">Aucune sélection automatique des candidats.</p></div></div>
        </div>
      </section>
      <section className="mx-auto max-w-6xl px-6 py-16">
        <h2 className="mb-8 font-semibold text-2xl tracking-tight">Trois étapes, du poste à la décision</h2>
        <ol className="grid gap-8 sm:grid-cols-3">{ETAPES.map(([t, d], i) => <li key={t} className="border-t-2 border-foreground pt-4"><span className="font-semibold text-primary text-xs">0{i + 1}</span><h3 className="mt-1 font-semibold">{t}</h3><p className="mt-1 text-muted-foreground text-sm">{d}</p></li>)}</ol>
      </section>
      <footer className="border-t bg-muted/40"><div className="mx-auto flex max-w-6xl flex-wrap justify-between gap-2 px-6 py-6 text-muted-foreground text-sm"><span>© 2026 NexHire</span><span>Aide à l'analyse · le recruteur reste responsable</span></div></footer>
    </div>
  )
}
