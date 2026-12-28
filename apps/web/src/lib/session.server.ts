import { auth } from '@clerk/tanstack-react-start/server'

/** The token that proves to the API who is signed in, or `null` if nobody is. */
export async function getSessionToken(): Promise<string | null> {
  const { getToken } = await auth()
  return getToken()
}
