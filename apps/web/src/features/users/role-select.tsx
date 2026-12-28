import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'

import type { Role } from '@/lib/api'

const LABELS: Record<Role, string> = { admin: 'Admin', reviewer: 'Reviewer' }

/** Takes an `id` for a visible label, or a `label` when there is none. */
export function RoleSelect({
  id,
  label,
  value,
  disabled,
  onChange,
}: {
  id?: string
  label?: string
  value: Role
  disabled?: boolean
  onChange: (role: Role) => void
}) {
  return (
    <Select
      value={value}
      disabled={disabled}
      onValueChange={(role) => onChange(role as Role)}
    >
      <SelectTrigger id={id} aria-label={label} className="w-32">
        <SelectValue />
      </SelectTrigger>
      <SelectContent>
        {Object.entries(LABELS).map(([role, text]) => (
          <SelectItem key={role} value={role}>
            {text}
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  )
}
