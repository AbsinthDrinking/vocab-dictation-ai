import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    redirect: '/practice',
  },
  {
    path: '/practice',
    name: 'Practice',
    component: () => import('@/views/Practice.vue'),
    meta: { title: '练习' },
  },
  {
    path: '/mistakes',
    name: 'Mistakes',
    component: () => import('@/views/Mistakes.vue'),
    meta: { title: '错词本' },
  },
  {
    path: '/plan',
    name: 'Plan',
    component: () => import('@/views/Plan.vue'),
    meta: { title: '学习计划' },
  },
  {
    path: '/report',
    name: 'Report',
    component: () => import('@/views/Report.vue'),
    meta: { title: '学习报告' },
  },
  {
    path: '/settings',
    name: 'Settings',
    component: () => import('@/views/Settings.vue'),
    meta: { title: '设置' },
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

// 路由守卫：更新页面标题
router.beforeEach((to) => {
  document.title = to.meta.title
    ? `${to.meta.title} - 词汇听写 AI`
    : '词汇听写 AI'
})

export default router
