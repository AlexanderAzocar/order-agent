import { afterEach, describe, expect, it, vi } from 'vitest'

import { forwardToApi } from '@/lib/api.server'

afterEach(() => vi.unstubAllGlobals())

function stubApi(answer: () => Promise<Response>) {
  const api = vi.fn<typeof fetch>(answer)
  vi.stubGlobal('fetch', api)
  return api
}

describe('forwardToApi', () => {
  it('keeps the path, query, body and cookie of the request', async () => {
    const api = stubApi(async () => new Response())

    await forwardToApi(
      new Request('https://web.test/api/users?page=2', {
        method: 'POST',
        headers: { cookie: 'session=abc' },
        body: '{"name":"Ana"}',
      }),
    )

    const [url, init] = api.mock.calls[0]
    expect(url).toBe('http://localhost:8000/users?page=2')
    expect(init?.method).toBe('POST')
    expect(new Headers(init?.headers).get('cookie')).toBe('session=abc')
    expect(new TextDecoder().decode(init?.body as ArrayBuffer)).toBe(
      '{"name":"Ana"}',
    )
  })

  it('returns the status and every cookie the API sets', async () => {
    const headers = new Headers([
      ['set-cookie', 'session=abc'],
      ['set-cookie', 'other=1'],
    ])
    stubApi(async () => new Response('{}', { status: 201, headers }))

    const response = await forwardToApi(new Request('https://web.test/api/x'))

    expect(response.status).toBe(201)
    expect(response.headers.getSetCookie()).toEqual(['session=abc', 'other=1'])
  })

  it('answers 502 when the API is down', async () => {
    vi.spyOn(console, 'error').mockImplementation(() => {})
    stubApi(() => Promise.reject(new TypeError('fetch failed')))

    const response = await forwardToApi(new Request('https://web.test/api/x'))

    expect(response.status).toBe(502)
    expect(await response.json()).toHaveProperty('detail')
  })
})
