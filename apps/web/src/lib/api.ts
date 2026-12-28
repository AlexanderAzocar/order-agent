import createClient from 'openapi-fetch'

import type { components, paths } from './api-schema'

export type User = components['schemas']['UserOut']
export type Role = components['schemas']['Role']

/**
 * The browser's client. Paths, bodies and responses are typed from FastAPI's
 * own schema (`make types`), so a change in the API breaks the build here.
 */
export const api = createClient<paths>({ baseUrl: '/api' })

/** The body of a successful response. Throws with the API's message otherwise. */
export async function unwrap<T>(
  request: Promise<{ data?: T; error?: unknown; response: Response }>,
): Promise<T> {
  const { data, error, response } = await request
  if (!response.ok) throw new Error(errorMessage(error))
  return data as T
}

/** FastAPI sends a string, or a list of field errors when validation fails. */
function errorMessage(body: unknown): string {
  const detail = (body as { detail?: string | Array<{ msg: string }> } | null)
    ?.detail
  const message = typeof detail === 'string' ? detail : detail?.[0]?.msg
  return message ?? 'Something went wrong. Try again.'
}
