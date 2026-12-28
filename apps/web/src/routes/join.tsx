import { SignUp } from '@clerk/tanstack-react-start'
import { createFileRoute } from '@tanstack/react-router'

/** Where the link of an invitation ends. The API sends this address to Clerk. */
export const Route = createFileRoute('/join')({ component: JoinPage })

function JoinPage() {
  return (
    <main className="flex min-h-svh items-center justify-center px-4 py-8">
      <SignUp routing="hash" />
    </main>
  )
}
