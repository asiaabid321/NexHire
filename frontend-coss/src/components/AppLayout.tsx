import { useEffect, useState, type CSSProperties } from 'react'
import { NavLink, Outlet, useLocation } from 'react-router-dom'
import { Briefcase, LayoutDashboard, LogOut, ScanSearch, UserCircle } from 'lucide-react'
import { Avatar, AvatarFallback } from '@/components/ui/avatar'
import { Button } from '@/components/ui/button'
import {
  Sidebar, SidebarContent, SidebarFooter, SidebarHeader, SidebarInset, SidebarMenu, SidebarMenuButton,
  SidebarMenuItem, SidebarProvider, SidebarTrigger,
} from '@/components/ui/sidebar'
import GlassWorkspace from '@/components/ui/glass-workspace'
import { api } from '@/lib/api'
import { useAuth } from '@/auth'

const MENU = [
  { to: '/tableau-de-bord', label: 'Tableau de bord', icone: LayoutDashboard },
  { to: '/offres', label: "Offres d'emploi", icone: Briefcase },
  { to: '/profil', label: 'Mon profil', icone: UserCircle },
]

export default function AppLayout() {
  const { user, logout } = useAuth()
  const { pathname } = useLocation()
  const [ia, setIa] = useState<{ actif: boolean; fournisseur: string } | null>(null)
  useEffect(() => { api.get('/statut').then((r) => setIa(r.data)).catch(() => setIa(null)) }, [])
  const initiales = (user?.nom || '?').split(' ').map((m) => m[0]).slice(0, 2).join('').toUpperCase()

  return (
    <GlassWorkspace className="min-h-svh">
    <SidebarProvider style={{ '--sidebar-width': '12.5rem' } as CSSProperties}>
      <Sidebar collapsible="icon">
        <SidebarHeader>
          <div className="flex items-center gap-2 px-1 py-1">
            <div className="grid size-8 shrink-0 place-items-center rounded-lg bg-primary text-primary-foreground"><ScanSearch className="size-4.5" /></div>
            <span className="font-semibold text-base group-data-[collapsible=icon]:hidden">NexHire</span>
          </div>
        </SidebarHeader>
        <SidebarContent className="px-2 pt-2">
          <SidebarMenu>
            {MENU.map(({ to, label, icone: Icone }) => (
              <SidebarMenuItem key={to}>
                <SidebarMenuButton render={<NavLink to={to} />} isActive={pathname.startsWith(to)} tooltip={label}>
                  <Icone /><span>{label}</span>
                </SidebarMenuButton>
              </SidebarMenuItem>
            ))}
          </SidebarMenu>
        </SidebarContent>
        <SidebarFooter>
          {ia && (
            <div className="flex items-center gap-2 px-2 text-muted-foreground text-xs group-data-[collapsible=icon]:hidden">
              <i className={`size-2 rounded-full ${ia.actif ? 'bg-primary' : 'bg-amber-500'}`} />
              {ia.actif ? `IA active · ${ia.fournisseur}` : 'IA non configurée'}
            </div>
          )}
          <div className="flex items-center gap-2 rounded-lg p-1">
            <Avatar className="size-8"><AvatarFallback>{initiales}</AvatarFallback></Avatar>
            <div className="min-w-0 flex-1 group-data-[collapsible=icon]:hidden">
              <div className="truncate font-medium text-sm">{user?.nom}</div>
              <div className="truncate text-muted-foreground text-xs">{user?.entreprise || user?.email}</div>
            </div>
            <Button variant="ghost" size="icon-sm" aria-label="Se déconnecter" onClick={logout} className="group-data-[collapsible=icon]:hidden"><LogOut /></Button>
          </div>
        </SidebarFooter>
      </Sidebar>
      <SidebarInset className="min-w-0 bg-transparent">
        <header className="verre flex h-12 bg-card items-center gap-2 border-b px-4 md:hidden"><SidebarTrigger /><span className="font-semibold">NexHire</span></header>
        <main className="mx-auto w-full max-w-6xl flex-1 p-4 sm:p-8"><Outlet /></main>
      </SidebarInset>
    </SidebarProvider>
    </GlassWorkspace>
  )
}
