import { useClerk } from '@clerk/tanstack-react-start'
import { Link } from '@tanstack/react-router'
import { ChevronsUpDown, LogOut, UserCog } from 'lucide-react'

import { BrandMark } from '@/components/brand-mark'
import { Button } from '@/components/ui/button'
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu'
import { SidebarTrigger } from '@/components/ui/sidebar'
import { useSignOut } from '@/features/auth/use-sign-out'
import { APP_NAME } from '@/lib/app'

import type { User } from '@/lib/api'

export function AppHeader({ user }: { user: User }) {
  const clerk = useClerk()
  const signOut = useSignOut()

  return (
    <header className="flex h-14 shrink-0 items-center gap-3 border-b bg-sidebar px-2 text-sidebar-foreground">
      <SidebarTrigger className="size-8" />
      <Link to="/" className="flex items-center gap-2 font-semibold">
        <BrandMark className="size-6" />
        {APP_NAME}
      </Link>

      <DropdownMenu>
        <DropdownMenuTrigger asChild>
          <Button variant="ghost" className="ml-auto">
            {user.name}
            <ChevronsUpDown aria-hidden />
          </Button>
        </DropdownMenuTrigger>
        <DropdownMenuContent align="end">
          <DropdownMenuLabel className="font-normal text-muted-foreground">
            {user.email}
          </DropdownMenuLabel>
          <DropdownMenuSeparator />
          <DropdownMenuItem onSelect={() => clerk.openUserProfile()}>
            <UserCog aria-hidden />
            Manage account
          </DropdownMenuItem>
          <DropdownMenuItem
            disabled={signOut.isPending}
            onSelect={() => signOut.mutate()}
          >
            <LogOut aria-hidden />
            Sign out
          </DropdownMenuItem>
        </DropdownMenuContent>
      </DropdownMenu>
    </header>
  )
}
