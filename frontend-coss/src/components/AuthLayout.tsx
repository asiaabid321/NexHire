import type { ReactNode } from 'react'
import { Link } from 'react-router-dom'
import { ArrowLeft } from 'lucide-react'
import GlassWorkspace from '@/components/ui/glass-workspace'
import { Card, CardPanel } from '@/components/ui/card'

export default function AuthLayout({ children }: { children: ReactNode }) {
  return (
    <GlassWorkspace className="min-h-svh rounded-none">
      <div className="mx-auto w-full max-w-sm py-4">
        <Link to="/" className="verre mb-3 inline-flex rounded-md border bg-card px-3 py-1.5 items-center gap-1.5 text-muted-foreground text-sm hover:text-foreground"><ArrowLeft className="size-3.5" />Accueil</Link>
        <Card className="verre"><CardPanel className="grid gap-5 p-6">{children}</CardPanel></Card>
      </div>
    </GlassWorkspace>
  )
}
