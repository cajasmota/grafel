import type { RouteRecordRaw } from 'vue-router'

export const routes: RouteRecordRaw[] = [
  {
    path: '/orders/:id',
    name: 'order',
    component: () => import('../views/OrderPage.vue'),
  },
]
