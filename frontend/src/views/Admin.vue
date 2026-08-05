<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import axios from 'axios'

const api = axios.create({ baseURL: '/api' })
const router = useRouter()
const auth = useAuthStore()
const users = ref<any[]>([])
const error = ref('')

onMounted(async () => {
  if (auth.user?.role !== 'admin') {
    router.push('/')
    return
  }
  try {
    const { data } = await api.get('/admin/users')
    users.value = data
  } catch (e: any) {
    error.value = e?.response?.data?.detail || '加载失败'
  }
})

function formatDate(d: string) {
  return d ? d.slice(0, 19).replace('T', ' ') : '-'
}
</script>

<template>
  <div class="max-w-4xl mx-auto min-h-full pb-8">
    <div class="page-header">
      <h1 class="page-title">用户管理</h1>
    </div>

    <p v-if="error" class="text-red-600 text-sm mb-4">{{ error }}</p>

    <div class="card overflow-hidden">
      <table class="w-full text-sm">
        <thead>
          <tr class="border-b border-warm-200 bg-warm-50">
            <th class="text-left px-4 py-3 text-gray-500 font-medium">用户名</th>
            <th class="text-left px-4 py-3 text-gray-500 font-medium">角色</th>
            <th class="text-left px-4 py-3 text-gray-500 font-medium">注册时间</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="u in users" :key="u.id" class="border-b border-warm-100 last:border-0 hover:bg-warm-50/50">
            <td class="px-4 py-3 text-gray-800">{{ u.username }}</td>
            <td class="px-4 py-3">
              <span :class="u.role === 'admin' ? 'tag-amber' : 'tag-gray'" class="tag text-xs">{{ u.role === 'admin' ? '管理员' : '用户' }}</span>
            </td>
            <td class="px-4 py-3 text-gray-400">{{ formatDate(u.created_at) }}</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>
