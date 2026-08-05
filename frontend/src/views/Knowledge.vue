<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { documentsApi } from '../api'

const docs = ref<any[]>([])
const searchQuery = ref('')
const showAddUrl = ref(false)
const urlForm = ref({ url: '', tags: '' })
const showDetail = ref<any>(null)
const uploading = ref(false)
const uploadError = ref('')

onMounted(load)
async function load() { const { data } = await documentsApi.list(); docs.value = data }

async function addUrl() {
  if (!urlForm.value.url) return
  await documentsApi.addUrl(urlForm.value.url, urlForm.value.tags.split(',').map(s => s.trim()).filter(Boolean))
  urlForm.value = { url: '', tags: '' }
  showAddUrl.value = false
  load()
}

async function search() {
  if (!searchQuery.value) { load(); return }
  const { data } = await documentsApi.search(searchQuery.value)
  docs.value = data
}

async function viewDetail(doc: any) {
  const { data } = await documentsApi.get(doc.id)
  showDetail.value = data
}

async function del(id: string) { if (!confirm('确认删除？')) return; await documentsApi.delete(id); load() }

async function handleUpload(e: Event) {
  const file = (e.target as HTMLInputElement).files?.[0]
  if (!file) return
  uploadError.value = ''
  uploading.value = true
  try {
    await documentsApi.upload(file)
    load()
  } catch (err: any) {
    uploadError.value = err?.response?.data?.detail || '上传失败，请检查文件格式或网络连接'
  } finally {
    uploading.value = false
    ;(e.target as HTMLInputElement).value = ''
  }
}

const typeLabel: Record<string, string> = { url: 'URL', pdf: 'PDF', word: 'Word', md: 'Markdown', doc: 'Word', docx: 'Word' }
const typeIcon: Record<string, string> = { url: '🌐', pdf: '📄', word: '📝', md: '📋', doc: '📝', docx: '📝' }
</script>

<template>
  <div class="max-w-5xl mx-auto min-h-full pb-8">
    <div class="page-header">
      <h1 class="page-title">知识库</h1>
      <div class="flex gap-3">
        <button @click="showAddUrl = !showAddUrl" class="btn-ghost">+ 添加 URL</button>
        <label class="btn-primary cursor-pointer">
          {{ uploading ? '上传中...' : '+ 上传文档' }}
          <input type="file" accept=".pdf,.doc,.docx,.md,.txt" @change="handleUpload" class="hidden" />
        </label>
      </div>
    </div>

    <p v-if="uploadError" class="text-sm text-red-600 bg-red-50 border border-red-200 rounded-lg px-4 py-2 mb-6">{{ uploadError }}</p>

    <div v-if="showAddUrl" class="card p-5 mb-6 space-y-4">
      <input v-model="urlForm.url" placeholder="输入网页 URL..." class="input" @keydown.enter="addUrl" />
      <div class="flex gap-3">
        <input v-model="urlForm.tags" placeholder="标签，逗号分隔" class="input flex-1" />
        <button @click="addUrl" class="btn-primary">抓取</button>
      </div>
    </div>

    <div class="mb-6 flex gap-3">
      <div class="relative flex-1">
        <svg class="absolute left-3 top-1/2 -translate-y-1/2 w-3.5 h-3.5 text-gray-400 z-10" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/></svg>
        <input v-model="searchQuery" @keydown.enter="search" placeholder="搜索文档..." class="input" style="padding-left:2.5rem" />
      </div>
      <button @click="search" class="btn-ghost">搜索</button>
    </div>

    <div v-if="showDetail" class="card p-6 mb-6">
      <div class="flex items-center justify-between mb-4">
        <h2 class="font-semibold text-lg text-gray-800">{{ showDetail.title }}</h2>
        <button @click="showDetail = null" class="btn-ghost text-sm">关闭</button>
      </div>
      <div class="text-sm text-gray-700 whitespace-pre-wrap leading-7">
        {{ showDetail.content_text?.slice(0, 5000) }}
      </div>
    </div>

    <div v-if="docs.length === 0" class="empty-state">
      <div class="empty-state-icon">
        <svg class="w-7 h-7 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M5 8h14M5 8a2 2 0 110-4h14a2 2 0 110 4M5 8v10a2 2 0 002 2h10a2 2 0 002-2V8m-9 4h4" /></svg>
      </div>
      <h3 class="empty-state-title">知识库为空</h3>
      <p class="empty-state-desc">添加 URL 或上传文档开始构建你的知识库</p>
    </div>

    <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
      <div v-for="d in docs" :key="d.id" class="card p-4 flex items-start gap-4 group cursor-pointer hover:border-amber-300 hover:-translate-y-0.5 transition-all" @click="viewDetail(d)">
        <span class="text-2xl mt-0.5">{{ typeIcon[d.type] || '📦' }}</span>
        <div class="flex-1 min-w-0">
          <div class="font-medium text-gray-800 truncate">{{ d.title }}</div>
          <div class="flex gap-1.5 mt-2 flex-wrap">
            <span class="tag-gray text-xs" :class="{'tag-purple': d.type === 'url', 'tag-blue': d.type === 'pdf', 'tag-green': d.type === 'word'}">{{ typeLabel[d.type] || d.type }}</span>
            <span v-for="tag in d.tags?.slice(0, 3)" :key="tag" class="tag-blue text-xs">{{ tag }}</span>
          </div>
          <div class="text-xs text-gray-400 mt-2">{{ d.created_at?.slice(0, 10) }}</div>
        </div>
        <button @click.stop="del(d.id)" class="opacity-0 group-hover:opacity-100 text-gray-400 hover:text-red-500 text-xs self-start mt-1 px-2 py-0.5 rounded hover:bg-red-50">删除</button>
      </div>
    </div>
  </div>
</template>
