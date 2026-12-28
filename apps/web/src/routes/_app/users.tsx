import { createFileRoute, redirect } from '@tanstack/react-router'

import { NewUserDialog } from '@/features/users/new-user-dialog'
import { UsersTable } from '@/features/users/users-table'

export const Route = createFileRoute('/_app/users')({
  beforeLoad: ({ context }) => {
    if (context.user.role !== 'admin') throw redirect({ to: '/' })
  },
  component: UsersPage,
})

function UsersPage() {
  const { user } = Route.useRouteContext()

  return (
    <div className="mx-auto flex w-full max-w-4xl flex-col gap-6">
      <div className="flex items-center justify-between gap-4">
        <h1 className="text-xl font-semibold">Users</h1>
        <NewUserDialog />
      </div>
      <UsersTable currentUserId={user.id} />
    </div>
  )
}
