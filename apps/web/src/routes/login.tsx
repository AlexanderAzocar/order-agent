import { SignIn } from '@clerk/tanstack-react-start'
import { createFileRoute, redirect } from '@tanstack/react-router'

import { getSession } from '@/lib/session.functions'

export const Route = createFileRoute('/login')({
  beforeLoad: async () => {
    const { status } = await getSession()
    if (status !== 'signed-out') throw redirect({ to: '/' })
  },
  component: LoginPage,
})

function LoginPage() {
  return (
    <main className="flex min-h-svh items-center justify-center px-4 py-8">
      <SignIn routing="hash" />
    </main>
  )
}
