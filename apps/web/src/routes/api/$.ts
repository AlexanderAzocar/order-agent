import { createFileRoute } from '@tanstack/react-router'

import { forwardToApi } from '@/lib/api.server'

export const Route = createFileRoute('/api/$')({
  server: { handlers: { ANY: ({ request }) => forwardToApi(request) } },
})
