import { Skeleton } from '@/components/ui/skeleton'
import { Switch } from '@/components/ui/switch'
import { RoleSelect } from './role-select'
import { useUpdateUser, useUsers } from './use-users'

import type { User } from '@/lib/api'

export function UsersTable({ currentUserId }: { currentUserId: string }) {
  const users = useUsers()

  if (users.isPending) return <Skeleton className="h-40 w-full" />
  if (users.isError) return <p role="alert">{users.error.message}</p>

  return (
    // Focusable, so a keyboard can scroll it when it does not fit.
    <div
      role="region"
      aria-label="Users"
      tabIndex={0}
      className="overflow-x-auto rounded-md border"
    >
      <table className="w-full text-left text-sm">
        <thead className="border-b text-muted-foreground">
          <tr>
            <th className="p-3 font-medium">User</th>
            <th className="p-3 font-medium">Role</th>
            <th className="p-3 font-medium">Can sign in</th>
          </tr>
        </thead>
        <tbody className="divide-y">
          {users.data.map((user) => (
            <UserRow
              key={user.id}
              user={user}
              isCurrentUser={user.id === currentUserId}
            />
          ))}
        </tbody>
      </table>
    </div>
  )
}

function UserRow({
  user,
  isCurrentUser,
}: {
  user: User
  isCurrentUser: boolean
}) {
  const update = useUpdateUser(user.id)
  // The API refuses to change your own access; the controls say so up front.
  const disabled = isCurrentUser || update.isPending

  return (
    <tr>
      <th scope="row" className="p-3 font-normal">
        <span className="font-medium">
          {user.name}
          {isCurrentUser ? ' (you)' : null}
        </span>
        <span className="block text-muted-foreground">{user.email}</span>
      </th>
      <td className="p-3">
        <RoleSelect
          label={`Role of ${user.name}`}
          value={user.role}
          disabled={disabled}
          onChange={(role) => update.mutate({ role })}
        />
      </td>
      <td className="p-3">
        <Switch
          aria-label={`${user.name} can sign in`}
          checked={user.is_active}
          disabled={disabled}
          onCheckedChange={(isActive) => update.mutate({ is_active: isActive })}
        />
      </td>
    </tr>
  )
}
