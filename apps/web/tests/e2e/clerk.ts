/** Clerk's own API, for what a test cannot do: read an inbox and clean up. */
async function clerkApi(method: string, path: string) {
  const response = await fetch(`https://api.clerk.com/v1${path}`, {
    method,
    headers: { authorization: `Bearer ${process.env.CLERK_SECRET_KEY}` },
  })
  if (!response.ok) {
    throw new Error(`Clerk answered ${response.status} to ${method} ${path}`)
  }
  return response.json()
}

/** The link that Clerk writes in the invitation email. */
export async function findInvitationLink(email: string): Promise<string> {
  const query = encodeURIComponent(email)
  const [invitation] = await clerkApi('GET', `/invitations?query=${query}`)
  return invitation.url
}

export async function deleteAccount(email: string) {
  const query = encodeURIComponent(email)
  const accounts = await clerkApi('GET', `/users?email_address=${query}`)
  for (const { id } of accounts) await clerkApi('DELETE', `/users/${id}`)
}
