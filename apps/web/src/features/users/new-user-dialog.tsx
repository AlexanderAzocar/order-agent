import { useState } from 'react'
import { z } from 'zod'

import {
  FormControl,
  FormDescription,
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
import { useCreateUser } from './use-users'

const newUser = z.object({
  name: z.string().trim().min(1, 'Enter a name').max(100),
  email: z.email('Enter a valid email'),
  password: z.string().min(12, 'Use at least 12 characters').max(128),
  role: z.enum(['admin', 'reviewer']),
})

const EMPTY: z.input<typeof newUser> = {
  name: '',
  email: '',
  password: '',
  role: 'reviewer',
}

export function NewUserDialog() {
  const [open, setOpen] = useState(false)

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>
        <Button>Add user</Button>
      </DialogTrigger>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Add user</DialogTitle>
          <DialogDescription>
            They can sign in as soon as you give them the password.
          </DialogDescription>
        </DialogHeader>
        <NewUserForm onCreated={() => setOpen(false)} />
      </DialogContent>
    </Dialog>
  )
}

const TEXT_FIELDS = [
  { name: 'name', label: 'Name', type: 'text' },
  { name: 'email', label: 'Email', type: 'email' },
  { name: 'password', label: 'Password', type: 'password' },
] as const

function NewUserForm({ onCreated }: { onCreated: () => void }) {
  const createUser = useCreateUser()
  const form = useMutationForm({
    schema: newUser,
    defaultValues: EMPTY,
    mutate: createUser.mutateAsync,
    errorField: 'email',
    onSuccess: onCreated,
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
                  autoComplete={type === 'password' ? 'new-password' : 'off'}
                  required
                  value={field.state.value}
                  onBlur={field.handleBlur}
                  onChange={(event) => field.handleChange(event.target.value)}
                />
              </FormControl>
              {type === 'password' ? (
                <FormDescription>At least 12 characters.</FormDescription>
              ) : null}
              <FormMessage />
            </FormItem>
          )}
        </form.Field>
      ))}

      <form.Field name="role">
        {(field) => (
          <div className="grid gap-2">
            <Label htmlFor="new-user-role">Role</Label>
            <RoleSelect
              id="new-user-role"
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
              {isSubmitting ? 'Adding…' : 'Add user'}
            </Button>
          )}
        </form.Subscribe>
      </DialogFooter>
    </form>
  )
}
