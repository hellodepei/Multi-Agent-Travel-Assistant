import { createRouter, createWebHistory } from 'vue-router'

import PlannerView from '@/views/PlannerView.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      name: 'planner',
      component: PlannerView,
    },
  ],
})

export default router
