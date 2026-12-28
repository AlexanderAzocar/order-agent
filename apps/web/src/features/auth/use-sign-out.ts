import { useMutation } from '@tanstack/react-query'
import { toast } from 'sonner'

import { api, unwrap } from '@/lib/api'

export function useSignOut() {
  return useMutation({
    mutationFn: () => unwrap(api.POST('/auth/logout')),
    // A full page load, so nothing the last person saw stays in memory.
    onSuccess: () => window.location.assign('/login'),
    onError: (error) => toast.error(error.message),
  })
}
