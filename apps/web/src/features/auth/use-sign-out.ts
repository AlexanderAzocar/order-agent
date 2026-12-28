import { useClerk } from '@clerk/tanstack-react-start'
import { useMutation } from '@tanstack/react-query'
import { toast } from 'sonner'

export function useSignOut() {
  const clerk = useClerk()

  return useMutation({
    // A full page load, so nothing the last person saw stays in memory.
    mutationFn: () => clerk.signOut(() => window.location.assign('/login')),
    onError: (error) => toast.error(error.message),
  })
}
