import { createServerFn } from '@tanstack/react-start'
import { getRequestHeader } from '@tanstack/react-start/server'

import { serverApi } from './api.server'

import type { User } from './api'

/**
 * Who is signed in, or `null`. Runs on the server, so the first page already
 * arrives with the answer instead of flashing the wrong screen.
 *
 * It decides what to draw. What a person may do is checked by the API.
 */
export const getUser = createServerFn({ method: 'GET' }).handler(
  async (): Promise<User | null> => {
    const { data, response } = await serverApi.GET('/auth/me', {
      headers: { cookie: getRequestHeader('cookie') },
    })
    if (response.status === 401) return null
    if (!data) throw new Error(`The API answered ${response.status}`)
    return data
  },
)
