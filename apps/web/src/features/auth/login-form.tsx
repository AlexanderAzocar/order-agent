import { useNavigate } from '@tanstack/react-router'
import { z } from 'zod'

import {
  FormControl,
  FormItem,
  FormLabel,
  FormMessage,
} from '@/components/form'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { useMutationForm } from '@/hooks/use-mutation-form'
import { api, unwrap } from '@/lib/api'
import { APP_NAME } from '@/lib/app'

const credentials = z.object({
  email: z.email('Enter a valid email'),
  password: z.string().min(1, 'Enter your password'),
})

export function LoginForm() {
  const navigate = useNavigate()
  const form = useMutationForm({
    schema: credentials,
    defaultValues: { email: '', password: '' },
    mutate: (body) => unwrap(api.POST('/auth/login', { body })),
    errorField: 'password',
    onSuccess: () => void navigate({ to: '/' }),
  })

  return (
    <form
      className="flex w-full max-w-sm flex-col gap-6"
      onSubmit={(event) => {
        event.preventDefault()
        void form.handleSubmit()
      }}
    >
      <h1 className="text-2xl font-semibold">Sign in to {APP_NAME}</h1>

      <form.Field name="email">
        {(field) => (
          <FormItem field={field}>
            <FormLabel>Email</FormLabel>
            <FormControl>
              <Input
                name="email"
                type="email"
                autoComplete="username"
                spellCheck={false}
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

      <form.Field name="password">
        {(field) => (
          <FormItem field={field}>
            <FormLabel>Password</FormLabel>
            <FormControl>
              <Input
                name="password"
                type="password"
                autoComplete="current-password"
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

      <form.Subscribe selector={(state) => state.isSubmitting}>
        {(isSubmitting) => (
          <Button type="submit" disabled={isSubmitting}>
            {isSubmitting ? 'Signing in…' : 'Sign in'}
          </Button>
        )}
      </form.Subscribe>
    </form>
  )
}
