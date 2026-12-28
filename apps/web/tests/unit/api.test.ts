import { describe, expect, it } from 'vitest'

import { unwrap } from '@/lib/api'

function failure(error: unknown) {
  const response = new Response(null, { status: 422 })
  return Promise.resolve({ error, response })
}

describe('unwrap', () => {
  it('returns the body of a successful response', async () => {
    const response = new Response()

    await expect(
      unwrap(Promise.resolve({ data: ['a'], response })),
    ).resolves.toEqual(['a'])
  })

  it.each([
    ['a message', { detail: 'Not signed in' }, 'Not signed in'],
    ['field errors', { detail: [{ msg: 'Too short' }] }, 'Too short'],
    ['nothing readable', undefined, 'Something went wrong. Try again.'],
  ])('throws when the API answers with %s', async (_, body, message) => {
    await expect(unwrap(failure(body))).rejects.toThrow(message)
  })
})
