import { createFileRoute } from '@tanstack/react-router'

import { forwardToApi } from '@/lib/api.server'
import { getSessionToken } from '@/lib/session.server'

export const Route = createFileRoute('/api/$')({
  server: {
    handlers: {
      ANY: async ({ request }) =>
        forwardToApi(request, await getSessionToken()),
    },
  },
})
