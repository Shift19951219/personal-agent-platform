<script setup lang="ts">
import { ref, watch } from 'vue'
import axios from 'axios'
import { renderAsync } from 'docx-preview'

const props = defineProps<{ src: string; visible: boolean; filename: string }>()
const emit = defineEmits(['close'])

const container = ref<HTMLElement | null>(null)
const loading = ref(false)
const error = ref('')

async function loadDoc() {
  if (!props.visible || !props.src) return
  loading.value = true
  error.value = ''
  try {
    const res = await axios.get(props.src, { responseType: 'blob' })
    const isZip = res.data && res.data.size > 2 &&
      res.data.slice(0, 2) && String.fromCharCode(res.data.slice(0, 2)[0], res.data.slice(0, 2)[1]) === 'PK'
    if (!isZip) {
      error.value = '此文件是旧版 Word 格式（OLE），无法在线渲染。请用 WPS 打开后另存为 .docx 格式，重新上传即可在线预览。'
      return
    }
    if (container.value) {
      container.value.innerHTML = ''
      await renderAsync(res.data, container.value)
    }
  } catch (e: any) {
    error.value = e?.message?.includes('central directory')
      ? '此文件不是标准 .docx 格式，无法在线渲染。请用 WPS 另存为 .docx 后重试。'
      : (e?.message || '预览失败')
  } finally {
    loading.value = false
  }
}

watch(() => props.visible, (v) => {
  if (v) {
    loadDoc()
    document.body.style.overflow = 'hidden'
  } else {
    document.body.style.overflow = ''
  }
})
</script>

<template>
  <div v-if="visible" class="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4" @click.self="emit('close')">
    <div class="bg-white rounded-xl w-full max-w-4xl h-[90vh] flex flex-col">
      <div class="flex items-center justify-between px-5 py-3 border-b border-warm-200">
        <span class="font-medium text-gray-800 truncate">{{ filename }}</span>
        <button @click="emit('close')" class="btn-ghost text-sm px-3 py-1">关闭</button>
      </div>
      <div class="flex-1 overflow-y-auto p-6 bg-warm-50">
        <div v-if="loading" class="text-center text-gray-400 py-20">加载中...</div>
        <div v-if="error" class="text-center text-red-500 py-20">{{ error }}<br /><a :href="src" download class="text-amber-600 mt-2 inline-block">或直接下载</a></div>
        <div ref="container" class="bg-white rounded-lg shadow-sm min-h-[50vh]"></div>
      </div>
    </div>
  </div>
</template>
