<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import Sidebar from './components/Sidebar.vue'
import AgentPanel from './components/AgentPanel.vue'
import { useAuthStore } from './stores/auth'

const router = useRouter()
const auth = useAuthStore()
const showAgent = ref(false)

async function logout() {
  await auth.logout()
  router.push('/login')
}
</script>

<template>
  <div class="flex h-screen overflow-hidden">
    <Sidebar />
    <div class="flex-1 flex flex-col overflow-hidden">
      <header class="h-14 border-b border-warm-200 bg-white/80 backdrop-blur flex items-center px-6 shrink-0">
        <span class="text-sm text-gray-500">Personal Agent Platform</span>
        <div class="ml-auto flex items-center gap-3">
          <span v-if="auth.user" class="text-sm text-gray-500">{{ auth.user.username }}</span>
          <router-link v-if="auth.user?.role === 'admin'" to="/admin" class="text-sm text-amber-600 font-medium hover:text-amber-700">管理</router-link>
          <button v-if="auth.user" @click="logout" class="btn-ghost text-sm">退出</button>
          <button @click="showAgent = !showAgent" class="btn-ghost text-sm flex items-center gap-1.5">
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" /></svg>
            Agent
          </button>
        </div>
      </header>
      <main class="flex-1 overflow-y-auto p-6">
        <router-view />
      </main>
    </div>
    <transition name="slide">
      <AgentPanel v-if="showAgent" @close="showAgent = false" />
    </transition>
  </div>
</template>
