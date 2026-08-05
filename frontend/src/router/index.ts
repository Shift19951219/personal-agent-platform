import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/login', name: 'Login', component: () => import('../views/Login.vue') },
    { path: '/', name: 'Dashboard', component: () => import('../views/Dashboard.vue') },
    { path: '/tasks', name: 'Tasks', component: () => import('../views/Tasks.vue') },
    { path: '/learnings', name: 'Learnings', component: () => import('../views/Learnings.vue') },
    { path: '/knowledge', name: 'Knowledge', component: () => import('../views/Knowledge.vue') },
    { path: '/reports', name: 'Reports', component: () => import('../views/Reports.vue') },
    { path: '/goals', name: 'Goals', component: () => import('../views/Goals.vue') },
    { path: '/settings', name: 'Settings', component: () => import('../views/Settings.vue') },
    { path: '/admin', name: 'Admin', component: () => import('../views/Admin.vue') },
  ]
})

router.beforeEach(async (to) => {
  if (to.path === '/login') return true
  const auth = useAuthStore()
  if (!auth.user) {
    try { await auth.loadMe() } catch { /* 401 时 store 已清空 */ }
  }
  if (!auth.user) return { path: '/login' }
  return true
})

export default router
