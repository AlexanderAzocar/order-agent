import { createFileRoute, redirect } from '@tanstack/react-router'

import { RouteStatus } from '@/components/route-status'
import { Button } from '@/components/ui/button'
import { useSignOut } from '@/features/auth/use-sign-out'
import { getSession } from '@/lib/session.functions'

export const Route = createFileRoute('/no-access')({
  beforeLoad: async () => {
    const { status } = await getSession()
    if (status !== 'no-access') throw redirect({ to: '/' })
  },
  component: NoAccessPage,
})

function NoAccessPage() {
  const signOut = useSignOut()

  return (
    <RouteStatus
      title="You do not have access"
      description="Ask an admin to invite you, or sign in with another account."
    >
      <Button disabled={signOut.isPending} onClick={() => signOut.mutate()}>
        Sign out
      </Button>
    </RouteStatus>
  )
}
