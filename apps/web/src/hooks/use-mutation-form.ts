import { useForm } from '@tanstack/react-form'
import type { DeepKeys, StandardSchemaV1 } from '@tanstack/react-form'

/**
 * A form that validates with a schema and ends in a request.
 *
 * It validates as the person types, resets when the request succeeds, and shows
 * the server's error in `errorField` when it does not.
 */
export function useMutationForm<
  TValues extends Record<string, unknown>,
  TParsed,
  TResult,
>({
  schema,
  defaultValues,
  mutate,
  errorField,
  onSuccess,
}: {
  schema: StandardSchemaV1<TValues, TParsed>
  defaultValues: TValues
  mutate: (values: TParsed) => Promise<TResult>
  errorField: DeepKeys<TValues>
  onSuccess: (result: TResult) => void
}) {
  return useForm({
    defaultValues,
    validators: { onChange: schema },
    onSubmit: async ({ value, formApi }) => {
      // `value` is what was typed; parsing again applies the schema's changes,
      // such as trimming. It cannot fail: `onChange` already passed.
      const parsed = await schema['~standard'].validate(value)
      if (parsed.issues) return

      try {
        const result = await mutate(parsed.value)
        formApi.reset()
        onSuccess(result)
      } catch (error) {
        const message =
          error instanceof Error ? error.message : 'Something went wrong'
        // Same shape a form validator returns. TypeScript cannot resolve the
        // computed key while `TValues` is generic, so the type comes from here.
        formApi.setErrorMap({
          onSubmit: { fields: { [errorField]: message } },
        } as Parameters<typeof formApi.setErrorMap>[0])
      }
    },
  })
}
