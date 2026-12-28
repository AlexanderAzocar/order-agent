import { useState } from 'react'
import { z } from 'zod'

import {
  FormControl,
  FormItem,
  FormLabel,
  FormMessage,
} from '@/components/form'
import { Button } from '@/components/ui/button'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from '@/components/ui/dialog'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { useMutationForm } from '@/hooks/use-mutation-form'
import { RoleSelect } from './role-select'
import { useInviteUser } from './use-users'

const invitation = z.object({
  name: z.string().trim().min(1, 'Enter a name').max(100),
  email: z.email('Enter a valid email'),
  role: z.enum(['admin', 'reviewer']),
})

const EMPTY: z.input<typeof invitation> = {
  name: '',
  email: '',
  role: 'reviewer',
}

export function InviteUserDialog() {
  const [open, setOpen] = useState(false)

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>
        <Button>Invite user</Button>
      </DialogTrigger>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Invite user</DialogTitle>
          <DialogDescription>
            They get an email with a link to create their account.
          </DialogDescription>
        </DialogHeader>
        <InviteUserForm onInvited={() => setOpen(false)} />
      </DialogContent>
    </Dialog>
  )
}

const TEXT_FIELDS = [
  { name: 'name', label: 'Name', type: 'text' },
  { name: 'email', label: 'Email', type: 'email' },
] as const

function InviteUserForm({ onInvited }: { onInvited: () => void }) {
  const inviteUser = useInviteUser()
  const form = useMutationForm({
    schema: invitation,
    defaultValues: EMPTY,
    mutate: inviteUser.mutateAsync,
    errorField: 'email',
    onSuccess: onInvited,
  })

  return (
    <form
      className="flex flex-col gap-4"
      onSubmit={(event) => {
        event.preventDefault()
        void form.handleSubmit()
      }}
    >
      {TEXT_FIELDS.map(({ name, label, type }) => (
        <form.Field key={name} name={name}>
          {(field) => (
            <FormItem field={field}>
              <FormLabel>{label}</FormLabel>
              <FormControl>
                <Input
                  name={name}
                  type={type}
                  // These are someone else's details, not the admin's own.
                  autoComplete="off"
                  required
                  value={field.state.value}
                  onBlur={field.handleBlur}
                  onChange={(event) => field.handleChange(event.target.value)}
                />
              </FormControl>
              <FormMessage />
            </FormItem>
          )}
        </form.Field>
      ))}

      <form.Field name="role">
        {(field) => (
          <div className="grid gap-2">
            <Label htmlFor="invite-user-role">Role</Label>
            <RoleSelect
              id="invite-user-role"
              value={field.state.value}
              onChange={field.handleChange}
            />
          </div>
        )}
      </form.Field>

      <DialogFooter>
        <form.Subscribe selector={(state) => state.isSubmitting}>
          {(isSubmitting) => (
            <Button type="submit" disabled={isSubmitting}>
              {isSubmitting ? 'Inviting…' : 'Invite user'}
            </Button>
          )}
        </form.Subscribe>
      </DialogFooter>
    </form>
  )
}
