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
  <div class="max-w-2xl mx-auto">
    <h1 class="text-2xl font-semibold text-gray-800 mb-6">设置</h1>

    <div class="card p-6 space-y-5">
      <h2 class="font-medium text-gray-800">LLM 配置</h2>
      <p class="text-sm text-gray-500">配置 AI Agent 的 LLM API。支持 OpenAI 兼容接口。</p>

      <div>
        <label class="text-sm text-gray-600">API Base URL</label>
        <input v-model="apiUrl" class="input mt-1" placeholder="https://api.openai.com/v1" />
      </div>
      <div>
        <label class="text-sm text-gray-600">API Key</label>
        <input v-model="apiKey" type="password" class="input mt-1" placeholder="sk-..." />
      </div>
      <div>
        <label class="text-sm text-gray-600">Model</label>
        <input v-model="model" class="input mt-1" placeholder="gpt-4o-mini" />
      </div>

      <div class="flex gap-2">
        <button @click="save" class="btn-primary text-sm">{{ saved ? '已保存' : '保存配置' }}</button>
        <button @click="testConnection" class="btn-ghost text-sm">测试连接</button>
      </div>
    </div>

    <div class="card p-6 mt-4 space-y-3">
      <h2 class="font-medium text-gray-800">关于</h2>
      <p class="text-sm text-gray-500">Personal Agent Platform v1.0</p>
      <p class="text-sm text-gray-500">技术栈: Vue 3 + FastAPI + SQLite</p>
    </div>
  </div>
</template>
