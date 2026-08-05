<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const auth = useAuthStore()

const mode = ref<'login' | 'register'>('login')
const username = ref('')
const password = ref('')
const showPw = ref(false)
const confirm = ref('')
const error = ref('')
const loading = ref(false)

async function submit() {
  error.value = ''
  if (mode.value === 'register' && password.value !== confirm.value) {
    error.value = '两次输入的密码不一致'
    return
  }
  loading.value = true
  try {
    if (mode.value === 'login') {
      await auth.login(username.value, password.value)
    } else {
      await auth.register(username.value, password.value)
    }
    router.push('/')
  } catch (e: any) {
    error.value = e?.response?.data?.detail || '操作失败，请重试'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="min-h-screen flex items-center justify-center bg-warm-50">
    <div class="card w-full max-w-sm p-8">
      <h1 class="text-xl font-semibold text-gray-800 text-center mb-1">Personal Agent Platform</h1>
      <p class="text-sm text-gray-400 text-center mb-6">个人工作学习管理系统</p>

      <div class="flex gap-2 mb-6">
        <button class="btn flex-1" :class="mode === 'login' ? 'btn-primary' : 'btn-ghost'" @click="mode = 'login'; error = ''">登录</button>
        <button class="btn flex-1" :class="mode === 'register' ? 'btn-primary' : 'btn-ghost'" @click="mode = 'register'; error = ''">注册</button>
      </div>

      <div class="space-y-4">
        <div>
          <label class="text-sm text-gray-600 mb-1 block">用户名</label>
          <input v-model="username" class="input" placeholder="请输入用户名" autocomplete="username" />
        </div>
        <div>
          <label class="text-sm text-gray-600 mb-1 block">密码</label>
          <div class="relative">
            <input v-model="password" :type="showPw ? 'text' : 'password'" class="input pr-10" placeholder="请输入密码" autocomplete="current-password" @keydown.enter="submit" />
            <button type="button" class="absolute right-2 top-1/2 -translate-y-1/2 text-gray-400 hover:text-gray-600 text-sm px-1" @click="showPw = !showPw">
              {{ showPw ? '🙈' : '👁' }}
            </button>
          </div>
        </div>
        <div v-if="mode === 'register'">
          <label class="text-sm text-gray-600 mb-1 block">确认密码</label>
          <div class="relative">
            <input v-model="confirm" :type="showPw ? 'text' : 'password'" class="input pr-10" placeholder="再次输入密码" autocomplete="new-password" @keydown.enter="submit" />
          </div>
        </div>

        <p v-if="error" class="text-sm text-red-600">{{ error }}</p>

        <button class="btn-primary w-full" :disabled="loading" @click="submit">
          {{ loading ? '处理中...' : (mode === 'login' ? '登 录' : '注 册') }}
        </button>
      </div>
    </div>
  </div>
</template>
