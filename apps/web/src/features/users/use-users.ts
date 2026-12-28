import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'

import { api, unwrap } from '@/lib/api'

import type { components } from '@/lib/api-schema'

type UserCreate = components['schemas']['UserCreate']
type UserUpdate = components['schemas']['UserUpdate']

const USERS = ['users']

export function useUsers() {
  return useQuery({
    queryKey: USERS,
    queryFn: () => unwrap(api.GET('/users')),
  })
}

export function useCreateUser() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: (body: UserCreate) => unwrap(api.POST('/users', { body })),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: USERS }),
  })
}

export function useUpdateUser(userId: string) {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: (body: UserUpdate) =>
      unwrap(
        api.PATCH('/users/{user_id}', {
          params: { path: { user_id: userId } },
          body,
        }),
      ),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: USERS }),
    onError: (error) => toast.error(error.message),
  })
}
