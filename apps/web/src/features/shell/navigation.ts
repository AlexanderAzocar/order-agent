import { Inbox, Users } from 'lucide-react'

import type { Role } from '@/lib/api'
import type { LinkProps } from '@tanstack/react-router'
import type { LucideIcon } from 'lucide-react'

interface NavItem {
  label: string
  icon: LucideIcon
  to: LinkProps['to']
  adminOnly?: boolean
}

const NAV_ITEMS: Array<NavItem> = [
  { label: 'Orders', icon: Inbox, to: '/' },
  { label: 'Users', icon: Users, to: '/users', adminOnly: true },
]

export function navItemsFor(role: Role): Array<NavItem> {
  return NAV_ITEMS.filter((item) => !item.adminOnly || role === 'admin')
}
