import { createRouter, createWebHistory, RouteRecordRaw } from 'vue-router'
import TraceResult from '@/pages/TraceResult.vue'
import AdLanding from '@/pages/AdLanding.vue'

const routes: RouteRecordRaw[] = [
  {
    path: '/ad',
    name: 'AdLanding',
    component: AdLanding,
  },
  {
    path: '/trace/:batchId?',
    name: 'TraceResult',
    component: TraceResult,
  },
  {
    path: '/:pathMatch(.*)*',
    redirect: '/trace',
  },
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
})

export default router
