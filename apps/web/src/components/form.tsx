import * as React from 'react'
import { Slot } from 'radix-ui'

import { cn } from '@/lib/utils'
import { Label } from '@/components/ui/label'

import type { Label as LabelPrimitive } from 'radix-ui'
import type { AnyFieldApi } from '@tanstack/react-form'

/**
 * Form primitives for TanStack Form, in the shape of shadcn's.
 *
 * They do the accessibility wiring TanStack Form leaves to its user: the label
 * points at the control, and the control at its description and its error.
 */

type FormFieldContextValue = {
  id: string
  field: AnyFieldApi
}

const FormFieldContext = React.createContext<FormFieldContextValue | null>(null)

function useFormField() {
  const context = React.useContext(FormFieldContext)

  if (!context) {
    throw new Error('useFormField must be used inside <FormItem>')
  }

  const { id, field } = context

  return {
    id,
    name: field.name,
    formItemId: `${id}-form-item`,
    formDescriptionId: `${id}-form-item-description`,
    formMessageId: `${id}-form-item-message`,
    error: fieldErrorMessage(field),
  }
}

/** Zod reports `{ message }`; an error set from the server's answer is a string. */
function errorMessage(error: unknown): string | undefined {
  const message =
    typeof error === 'string'
      ? error
      : (error as { message?: unknown } | null | undefined)?.message

  return typeof message === 'string' && message ? message : undefined
}

/** The error to show for a field, or `undefined` until it has been touched. */
function fieldErrorMessage(field: AnyFieldApi): string | undefined {
  if (!field.state.meta.isTouched) return undefined

  const errors = field.state.meta.errors as Array<unknown>

  return errors.map(errorMessage).find((message) => message !== undefined)
}

function FormItem({
  field,
  className,
  ...props
}: React.ComponentProps<'div'> & { field: AnyFieldApi }) {
  const id = React.useId()
  const value = React.useMemo(() => ({ id, field }), [id, field])

  return (
    <FormFieldContext.Provider value={value}>
      <div
        data-slot="form-item"
        className={cn('grid gap-2', className)}
        {...props}
      />
    </FormFieldContext.Provider>
  )
}

function FormLabel({
  className,
  ...props
}: React.ComponentProps<typeof LabelPrimitive.Root>) {
  const { error, formItemId } = useFormField()

  return (
    <Label
      data-slot="form-label"
      data-error={!!error}
      className={cn('data-[error=true]:text-destructive', className)}
      htmlFor={formItemId}
      {...props}
    />
  )
}

function FormControl({ ...props }: React.ComponentProps<typeof Slot.Root>) {
  const { error, formItemId, formDescriptionId, formMessageId } = useFormField()

  return (
    <Slot.Root
      data-slot="form-control"
      id={formItemId}
      aria-describedby={
        error ? `${formDescriptionId} ${formMessageId}` : formDescriptionId
      }
      aria-invalid={!!error}
      {...props}
    />
  )
}

function FormDescription({ className, ...props }: React.ComponentProps<'p'>) {
  const { formDescriptionId } = useFormField()

  return (
    <p
      data-slot="form-description"
      id={formDescriptionId}
      className={cn('text-sm text-muted-foreground', className)}
      {...props}
    />
  )
}

function FormMessage({ className, ...props }: React.ComponentProps<'p'>) {
  const { error, formMessageId } = useFormField()
  const body = error ?? props.children

  if (!body) {
    return null
  }

  return (
    <p
      data-slot="form-message"
      id={formMessageId}
      className={cn('text-sm text-destructive', className)}
      {...props}
    >
      {body}
    </p>
  )
}

export {
  useFormField,
  FormItem,
  FormLabel,
  FormControl,
  FormDescription,
  FormMessage,
}
