import { apiClient } from './client'
import type { PlanResponseEnvelope } from '@/types/plan'

export async function createPlan(userQuery: string, includeDebug = true): Promise<PlanResponseEnvelope> {
  const response = await apiClient.post<PlanResponseEnvelope>('/api/plan', {
    user_query: userQuery,
    include_debug: includeDebug,
  })
  return response.data
}

export async function getHealth() {
  const response = await apiClient.get('/api/health')
  return response.data
}
