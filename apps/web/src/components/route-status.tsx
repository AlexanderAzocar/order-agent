import { Link, useRouter } from '@tanstack/react-router'

import { Button } from '@/components/ui/button'

import type { ErrorComponentProps } from '@tanstack/react-router'

export function RouteError({ error, reset }: ErrorComponentProps) {
  const router = useRouter()

  return (
    <RouteStatus
      title="This page could not load"
      // The real message may name internals, so only a developer sees it.
      description={
        import.meta.env.DEV ? String(error) : 'Try again in a moment.'
      }
    >
      <Button
        onClick={() => {
          reset()
          void router.invalidate()
        }}
      >
        Try again
      </Button>
    </RouteStatus>
  )
}

export function RouteNotFound() {
  return (
    <RouteStatus
      title="Page not found"
      description="The address may be old or mistyped."
    >
      <Button asChild>
        <Link to="/">Go to the start</Link>
      </Button>
    </RouteStatus>
  )
}

export function RouteStatus({
  title,
  description,
  children,
}: {
  title: string
  description: string
  children: React.ReactNode
}) {
  return (
    <main className="flex min-h-svh flex-col items-center justify-center gap-4 p-6 text-center">
      <h1 className="text-xl font-semibold">{title}</h1>
      <p className="max-w-prose text-sm text-muted-foreground">{description}</p>
      {children}
    </main>
  )
}
