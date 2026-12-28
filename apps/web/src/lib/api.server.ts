import createClient from 'openapi-fetch'

import type { paths } from './api-schema'

const API_URL = process.env.API_URL ?? 'http://localhost:8000'

/** The server's client, for code that runs before the page reaches the browser. */
export const serverApi = createClient<paths>({ baseUrl: API_URL })

/** The header that tells the API who is signed in. */
export function bearer(token: string) {
  return { authorization: `Bearer ${token}` }
}

/**
 * Sends a browser request for `/api/*` to FastAPI and returns its answer.
 *
 * The browser only ever knows this origin: there is no CORS to configure, the
 * session cookie belongs to the site, and the API can stay off the internet.
 */
export async function forwardToApi(
  request: Request,
  token: string | null,
): Promise<Response> {
  const { pathname, search } = new URL(request.url)

  const headers = new Headers(request.headers)
  // They describe the browser's connection to this server, not ours to the API.
  for (const name of ['host', 'connection', 'content-length']) {
    headers.delete(name)
  }
  // The API only trusts the session this server has already checked.
  headers.delete('cookie')
  headers.delete('authorization')
  if (token) headers.set('authorization', bearer(token).authorization)
  // `fetch` would decompress the body and leave the header saying it is not.
  headers.set('accept-encoding', 'identity')

  const hasBody = request.method !== 'GET' && request.method !== 'HEAD'

  try {
    const response = await fetch(
      `${API_URL}${pathname.slice('/api'.length)}${search}`,
      {
        method: request.method,
        headers,
        body: hasBody ? await request.arrayBuffer() : undefined,
        redirect: 'manual',
      },
    )
    return new Response(response.body, response)
  } catch (error) {
    console.error('The API did not answer', error)
    return Response.json(
      { detail: 'The server is not available. Try again in a moment.' },
      { status: 502 },
    )
  }
}
