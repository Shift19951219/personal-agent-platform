<script setup lang="ts">
import { ref, nextTick, watch } from 'vue'
import { agentApi } from '../api'

defineEmits(['close'])

const messages = ref<{role: string; content: string}[]>([])
const input = ref('')
const loading = ref(false)
const chatRef = ref<HTMLElement>()

async function send() {
  const msg = input.value.trim()
  if (!msg || loading.value) return
  messages.value.push({ role: 'user', content: msg })
  input.value = ''
  loading.value = true
  await nextTick()
  if (chatRef.value) chatRef.value.scrollTop = chatRef.value.scrollHeight
  try {
    const { data } = await agentApi.chat(msg)
    messages.value.push({ role: 'assistant', content: data.reply })
  } catch {
    messages.value.push({ role: 'assistant', content: '抱歉，出了点问题，请稍后再试。' })
  }
  loading.value = false
  await nextTick()
  if (chatRef.value) chatRef.value.scrollTop = chatRef.value.scrollHeight
}
</script>

<template>
  <div class="w-96 bg-white border-l border-warm-200 flex flex-col shrink-0 shadow-lg">
    <div class="h-14 flex items-center justify-between px-4 border-b border-warm-200">
      <span class="font-medium text-sm text-gray-800 flex items-center gap-2">
        <svg class="w-5 h-5 text-amber-500" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" /></svg>
        Agent 助手
      </span>
      <button @click="$emit('close')" class="btn-ghost p-1"><svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/></svg></button>
    </div>
    <div ref="chatRef" class="flex-1 overflow-y-auto p-4 space-y-4">
      <div v-if="messages.length === 0" class="text-center text-gray-400 text-sm mt-8">
        <p class="mb-2">我是你的个人助手</p>
        <p>试试问我：</p>
        <ul class="mt-2 space-y-1">
          <li>"帮我看看今天有什么任务"</li>
          <li>"生成本周周报"</li>
          <li>"搜索关于 Docker 的文档"</li>
          <li>"记录我学习了 Vue 3"</li>
        </ul>
      </div>
      <div v-for="(m, i) in messages" :key="i" :class="m.role === 'user' ? 'flex justify-end' : 'flex justify-start'">
        <div :class="m.role === 'user' ? 'bg-amber-500 text-white' : 'bg-warm-100 text-gray-800'"
          class="max-w-[85%] rounded-2xl px-4 py-2.5 text-sm leading-relaxed whitespace-pre-wrap">
          {{ m.content }}
        </div>
      </div>
      <div v-if="loading" class="flex justify-start">
        <div class="bg-warm-100 rounded-2xl px-4 py-2.5">
          <span class="flex gap-1"><span class="w-1.5 h-1.5 bg-gray-400 rounded-full animate-bounce" style="animation-delay:0ms"/><span class="w-1.5 h-1.5 bg-gray-400 rounded-full animate-bounce" style="animation-delay:150ms"/><span class="w-1.5 h-1.5 bg-gray-400 rounded-full animate-bounce" style="animation-delay:300ms"/></span>
        </div>
      </div>
    </div>
    <div class="p-4 border-t border-warm-200">
      <div class="flex gap-2">
        <input v-model="input" @keydown.enter="send" placeholder="输入消息..." class="input flex-1 text-sm" />
        <button @click="send" :disabled="loading" class="btn-primary px-3"><svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8"/></svg></button>
      </div>
    </div>
  </div>
</template>
