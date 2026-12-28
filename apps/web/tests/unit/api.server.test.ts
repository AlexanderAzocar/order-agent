import { afterEach, describe, expect, it, vi } from 'vitest'

import { forwardToApi } from '@/lib/api.server'

afterEach(() => vi.unstubAllGlobals())

function stubApi(answer: () => Promise<Response>) {
  const api = vi.fn<typeof fetch>(answer)
  vi.stubGlobal('fetch', api)
  return api
}

describe('forwardToApi', () => {
  it('keeps the path, query and body of the request', async () => {
    const api = stubApi(async () => new Response())

    await forwardToApi(
      new Request('https://web.test/api/users?page=2', {
        method: 'POST',
        body: '{"name":"Ana"}',
      }),
      null,
    )

    const [url, init] = api.mock.calls[0]
    expect(url).toBe('http://localhost:8000/users?page=2')
    expect(init?.method).toBe('POST')
    expect(new TextDecoder().decode(init?.body as ArrayBuffer)).toBe(
      '{"name":"Ana"}',
    )
  })

  it.each([
    ['the checked session', 'checked', 'Bearer checked'],
    ['nothing when nobody is signed in', null, null],
  ])('proves who is signed in with %s', async (_, token, expected) => {
    const api = stubApi(async () => new Response())
    const headers = { cookie: 'session=abc', authorization: 'Bearer invented' }

    await forwardToApi(
      new Request('https://web.test/api/x', { headers }),
      token,
    )

    const sent = new Headers(api.mock.calls[0][1]?.headers)
    expect(sent.get('authorization')).toBe(expected)
    expect(sent.has('cookie')).toBe(false)
  })

  it('returns the status and every cookie the API sets', async () => {
    const headers = new Headers([
      ['set-cookie', 'session=abc'],
      ['set-cookie', 'other=1'],
    ])
    stubApi(async () => new Response('{}', { status: 201, headers }))

    const response = await forwardToApi(
      new Request('https://web.test/api/x'),
      null,
    )

    expect(response.status).toBe(201)
    expect(response.headers.getSetCookie()).toEqual(['session=abc', 'other=1'])
  })

  it('answers 502 when the API is down', async () => {
    vi.spyOn(console, 'error').mockImplementation(() => {})
    stubApi(() => Promise.reject(new TypeError('fetch failed')))

    const response = await forwardToApi(
      new Request('https://web.test/api/x'),
      null,
    )

    expect(response.status).toBe(502)
    expect(await response.json()).toHaveProperty('detail')
  })
})
