import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', name: 'Dashboard', component: () => import('../views/Dashboard.vue') },
    { path: '/tasks', name: 'Tasks', component: () => import('../views/Tasks.vue') },
    { path: '/learnings', name: 'Learnings', component: () => import('../views/Learnings.vue') },
    { path: '/knowledge', name: 'Knowledge', component: () => import('../views/Knowledge.vue') },
    { path: '/reports', name: 'Reports', component: () => import('../views/Reports.vue') },
    { path: '/goals', name: 'Goals', component: () => import('../views/Goals.vue') },
    { path: '/settings', name: 'Settings', component: () => import('../views/Settings.vue') },
  ]
})

export default router
