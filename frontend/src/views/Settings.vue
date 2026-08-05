<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { agentApi } from '../api'

const apiUrl = ref('')
const apiKey = ref('')
const model = ref('')
const saved = ref(false)

onMounted(() => {
  apiUrl.value = localStorage.getItem('llm_base_url') || 'https://api.openai.com/v1'
  apiKey.value = localStorage.getItem('llm_api_key') || ''
  model.value = localStorage.getItem('llm_model') || 'gpt-4o-mini'
})

function save() {
  localStorage.setItem('llm_base_url', apiUrl.value)
  localStorage.setItem('llm_api_key', apiKey.value)
  localStorage.setItem('llm_model', model.value)
  saved.value = true
  setTimeout(() => saved.value = false, 2000)
}

async function testConnection() {
  const { data } = await agentApi.chat('你好')
  alert('Agent 回复: ' + data.reply)
}
</script>

<template>
  <div class="max-w-2xl mx-auto min-h-full pb-8">
    <h1 class="page-title mb-8">设置</h1>

    <div class="card p-6 space-y-5">
      <div class="flex items-center gap-3 pb-4 border-b border-warm-100">
        <div class="w-10 h-10 bg-amber-50 rounded-xl flex items-center justify-center">
          <svg class="w-5 h-5 text-amber-600" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.066 2.573c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.573 1.066c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.066-2.573c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z"/><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"/></svg>
        </div>
        <div>
          <h2 class="font-medium text-gray-800">LLM 配置</h2>
          <p class="text-sm text-gray-500 mt-0.5">配置 AI Agent 的 LLM API，支持 OpenAI 兼容接口</p>
        </div>
      </div>

      <div class="space-y-4">
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1.5">API Base URL</label>
          <input v-model="apiUrl" class="input" placeholder="https://api.openai.com/v1" />
        </div>
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1.5">API Key</label>
          <input v-model="apiKey" type="password" class="input" placeholder="sk-..." />
        </div>
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1.5">Model</label>
          <input v-model="model" class="input" placeholder="gpt-4o-mini" />
        </div>
      </div>

      <div class="flex gap-3 pt-4 border-t border-warm-100">
        <button @click="save" class="btn-primary">{{ saved ? '已保存 ✓' : '保存配置' }}</button>
        <button @click="testConnection" class="btn-ghost">测试连接</button>
      </div>
    </div>

    <div class="card p-6 mt-6 space-y-3">
      <div class="flex items-center gap-3 pb-4 border-b border-warm-100">
        <div class="w-10 h-10 bg-gray-50 rounded-xl flex items-center justify-center">
          <svg class="w-5 h-5 text-gray-500" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"/></svg>
        </div>
        <div>
          <h2 class="font-medium text-gray-800">关于</h2>
          <p class="text-sm text-gray-500 mt-0.5">Personal Agent Platform v1.1.0</p>
        </div>
      </div>
      <div class="grid grid-cols-2 gap-3 text-sm">
        <div class="bg-warm-50 rounded-lg px-3 py-2">
          <span class="text-gray-400">前端</span>
          <p class="text-gray-700 font-medium">Vue 3 + Tailwind</p>
        </div>
        <div class="bg-warm-50 rounded-lg px-3 py-2">
          <span class="text-gray-400">后端</span>
          <p class="text-gray-700 font-medium">FastAPI + SQLite</p>
        </div>
      </div>
    </div>
  </div>
</template>
