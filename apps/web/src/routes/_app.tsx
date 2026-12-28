import { Outlet, createFileRoute, redirect } from '@tanstack/react-router'

import { SidebarInset, SidebarProvider } from '@/components/ui/sidebar'
import { AppHeader } from '@/features/shell/app-header'
import { AppSidebar } from '@/features/shell/app-sidebar'
import { getSession } from '@/lib/session.functions'

/** Every screen under `_app/` needs a session; the check lives only here. */
export const Route = createFileRoute('/_app')({
  beforeLoad: async () => {
    const session = await getSession()
    if (session.status === 'signed-out') throw redirect({ to: '/login' })
    if (session.status === 'no-access') throw redirect({ to: '/no-access' })
    return { user: session.user }
  },
  component: AppLayout,
})

function AppLayout() {
  const { user } = Route.useRouteContext()

  return (
    <SidebarProvider className="h-svh min-h-0 flex-col overflow-hidden">
      <AppHeader user={user} />
      <div className="flex min-h-0 flex-1">
        <AppSidebar role={user.role} />
        <SidebarInset className="min-w-0 overflow-y-auto p-6">
          <Outlet />
        </SidebarInset>
      </div>
    </SidebarProvider>
  )
}
