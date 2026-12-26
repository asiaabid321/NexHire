import { toastManager } from '@/components/ui/toast'

export const notify = {
  success: (title: string) => toastManager.add({ title, type: 'success' }),
  error: (title: string) => toastManager.add({ title, type: 'error' }),
}
