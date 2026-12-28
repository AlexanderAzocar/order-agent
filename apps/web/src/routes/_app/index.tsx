import { createFileRoute } from '@tanstack/react-router'

export const Route = createFileRoute('/_app/')({ component: Home })

function Home() {
  const { user } = Route.useRouteContext()

  return (
    <div className="flex flex-col gap-2">
      <h1 className="text-xl font-semibold">Hello, {user.name}</h1>
      <p className="text-sm text-muted-foreground">
        Orders waiting for your review will appear here.
      </p>
    </div>
  )
}
