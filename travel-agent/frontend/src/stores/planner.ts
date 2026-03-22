import { defineStore } from 'pinia'

import { createPlan, getHealth } from '@/api/plan'
import type { PresentedPlan } from '@/types/plan'

export const usePlannerStore = defineStore('planner', {
  state: () => ({
    loading: false,
    plan: null as PresentedPlan | null,
    warnings: [] as string[],
    error: '',
    apiHealthy: true,
  }),
  actions: {
    async checkHealth() {
      try {
        await getHealth()
        this.apiHealthy = true
      } catch {
        this.apiHealthy = false
      }
    },
    async generate(userQuery: string) {
      this.loading = true
      this.error = ''
      try {
        const result = await createPlan(userQuery, true)
        this.plan = result.data
        this.warnings = result.warnings || []
      } catch (error: any) {
        this.error = error?.response?.data?.detail || error?.message || '规划请求失败'
      } finally {
        this.loading = false
      }
    },
    clear() {
      this.plan = null
      this.warnings = []
      this.error = ''
    },
  },
})
