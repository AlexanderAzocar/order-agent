import { createFileRoute, redirect } from '@tanstack/react-router'

import { LoginForm } from '@/features/auth/login-form'
import { getUser } from '@/lib/session.functions'

export const Route = createFileRoute('/login')({
  // The form is drawn in the browser, when it already works. Drawn on the
  // server, a quick click would submit it natively and lose the password.
  ssr: 'data-only',
  beforeLoad: async () => {
    if (await getUser()) throw redirect({ to: '/' })
  },
  component: LoginPage,
})

function LoginPage() {
  return (
    <main className="flex min-h-svh items-center justify-center px-4 py-8">
      <LoginForm />
    </main>
  )
}
