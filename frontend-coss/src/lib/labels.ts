export type Niveau = 'forte' | 'moyenne' | 'faible' | 'non_analyse'

export const NIVEAUX_COURTS: Record<Niveau, string> = { forte: 'Forte', moyenne: 'Moyenne', faible: 'Faible', non_analyse: 'Non analysée' }
export const DECISIONS: Record<string, string> = { a_examiner: 'À examiner', a_contacter: 'À contacter', non_retenue: 'Non retenue' }
export const COULEURS: Record<Niveau, string> = { forte: '#1f8069', moyenne: '#d29a2e', faible: '#b8523f', non_analyse: '#aab4af' }
export const VARIANTES: Record<Niveau, 'success' | 'warning' | 'error' | 'outline'> = { forte: 'success', moyenne: 'warning', faible: 'error', non_analyse: 'outline' }

export const dateFr = (iso?: string) =>
  iso ? new Date(iso + (iso.endsWith('Z') ? '' : 'Z')).toLocaleDateString('fr-FR', { day: 'numeric', month: 'short', year: 'numeric' }) : ''
