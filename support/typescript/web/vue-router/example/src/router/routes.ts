import type { RouteRecordRaw } from 'vue-router'

export const routes: RouteRecordRaw[] = [
  {
    path: '/',
    name: 'home',
    component: () => import('../views/HomePage.vue'),
  },
  {
    path: '/orders/:id',
    name: 'order',
    component: () => import('../views/OrderPage.vue'),
    children: [
      { path: 'items', name: 'order-items', component: () => import('../views/OrderItems.vue') },
      { path: '/standalone', name: 'standalone', component: () => import('../views/Standalone.vue') },
    ],
  },
  {
    path: '/dup-a',
    name: 'duplicate',
    component: () => import('../views/HomePage.vue'),
  },
  {
    path: '/dup-b',
    name: 'duplicate',
    component: () => import('../views/Standalone.vue'),
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'not-found',
    component: () => import('../views/NotFound.vue'),
  },
]
