import { defineStore } from 'pinia'
import { ref } from 'vue'
import { authApi } from '../api'

export interface AuthUser {
  id: string
  username: string
  role?: string
}

export const useAuthStore = defineStore('auth', () => {
  const user = ref<AuthUser | null>(null)

  async function loadMe() {
    try {
      user.value = (await authApi.me()).data
    } catch {
      user.value = null
    }
  }

  async function login(username: string, password: string) {
    user.value = (await authApi.login(username, password)).data
  }

  async function register(username: string, password: string) {
    user.value = (await authApi.register(username, password)).data
  }

  async function logout() {
    try { await authApi.logout() } catch { /* ignore */ }
    user.value = null
  }

  return { user, loadMe, login, register, logout }
})
