import { Link, useMatchRoute } from '@tanstack/react-router'

import {
  Sidebar,
  SidebarContent,
  SidebarGroup,
  SidebarMenu,
  SidebarMenuButton,
  SidebarMenuItem,
} from '@/components/ui/sidebar'
import { navItemsFor } from './navigation'

import type { Role } from '@/lib/api'

export function AppSidebar({ role }: { role: Role }) {
  const matchRoute = useMatchRoute()

  return (
    // The header spans the full width, so the sidebar starts below it.
    <Sidebar collapsible="icon" className="top-14 bottom-0 h-auto">
      <SidebarContent>
        <SidebarGroup>
          <nav aria-label="Main">
            <SidebarMenu>
              {navItemsFor(role).map((item) => {
                const isActive = Boolean(matchRoute({ to: item.to }))
                return (
                  <SidebarMenuItem key={item.label}>
                    <SidebarMenuButton
                      asChild
                      tooltip={item.label}
                      isActive={isActive}
                    >
                      <Link to={item.to}>
                        <item.icon aria-hidden />
                        <span>{item.label}</span>
                      </Link>
                    </SidebarMenuButton>
                  </SidebarMenuItem>
                )
              })}
            </SidebarMenu>
          </nav>
        </SidebarGroup>
      </SidebarContent>
    </Sidebar>
  )
}
