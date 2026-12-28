import { createServerFn } from '@tanstack/react-start'

import { bearer, serverApi } from './api.server'
import { getSessionToken } from './session.server'

import type { User } from './api'

export type Session =
  | { status: 'signed-out' }
  /** Clerk knows them, but nobody invited them here or their access was removed. */
  | { status: 'no-access' }
  | { status: 'active'; user: User }

/**
 * Who is using the site. Runs on the server, so the first page already arrives
 * with the answer instead of flashing the wrong screen.
 *
 * It decides what to draw. What a person may do is checked by the API.
 */
export const getSession = createServerFn({ method: 'GET' }).handler(
  async (): Promise<Session> => {
    const token = await getSessionToken()
    if (!token) return { status: 'signed-out' }

    const { data, response } = await serverApi.GET('/auth/me', {
      headers: bearer(token),
    })
    if (response.status === 403) return { status: 'no-access' }
    // A 401 too: Clerk has just accepted this session, so sending the person to
    // sign in again would loop. It usually means the API has another WEB_URL.
    if (!data) throw new Error(`The API answered ${response.status}`)
    return { status: 'active', user: data }
  },
)
