<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { documentsApi } from '../api'

const docs = ref<any[]>([])
const searchQuery = ref('')
const showAddUrl = ref(false)
const urlForm = ref({ url: '', tags: '' })
const showDetail = ref<any>(null)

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
  await documentsApi.upload(file)
  load()
}

const typeLabel: Record<string, string> = { url: 'URL', pdf: 'PDF', word: 'Word', md: 'Markdown', doc: 'Word', docx: 'Word' }
const typeIcon: Record<string, string> = { url: '🌐', pdf: '📄', word: '📝', md: '📋', doc: '📝', docx: '📝' }
</script>

<template>
  <div class="max-w-5xl mx-auto">
    <div class="flex items-center justify-between mb-6">
      <h1 class="text-2xl font-semibold text-gray-800">知识库</h1>
      <div class="flex gap-2">
        <button @click="showAddUrl = !showAddUrl" class="btn-ghost text-sm">+ 添加 URL</button>
        <label class="btn-ghost text-sm cursor-pointer">
          + 上传文档
          <input type="file" accept=".pdf,.doc,.docx,.md,.txt" @change="handleUpload" class="hidden" />
        </label>
      </div>
    </div>

    <div v-if="showAddUrl" class="card p-4 mb-4 space-y-3">
      <input v-model="urlForm.url" placeholder="输入网页 URL..." class="input text-sm" @keydown.enter="addUrl" />
      <div class="flex gap-2">
        <input v-model="urlForm.tags" placeholder="标签，逗号分隔" class="input text-sm flex-1" />
        <button @click="addUrl" class="btn-primary text-sm">抓取</button>
      </div>
    </div>

    <div class="mb-4 flex gap-2">
      <input v-model="searchQuery" @keydown.enter="search" placeholder="搜索文档..." class="input flex-1 text-sm" />
      <button @click="search" class="btn-ghost text-sm">搜索</button>
    </div>

    <div v-if="showDetail" class="card p-6 mb-4">
      <div class="flex justify-between mb-4">
        <h2 class="font-semibold text-lg">{{ showDetail.title }}</h2>
        <button @click="showDetail = null" class="text-gray-400 hover:text-gray-600">关闭</button>
      </div>
      <div class="prose prose-sm max-w-none whitespace-pre-wrap text-sm text-gray-700 leading-relaxed">
        {{ showDetail.content_text?.slice(0, 5000) }}
      </div>
    </div>

    <div class="grid grid-cols-2 gap-3">
      <div v-for="d in docs" :key="d.id" class="card p-4 flex items-start gap-3 group cursor-pointer hover:border-amber-300" @click="viewDetail(d)">
        <span class="text-2xl">{{ typeIcon[d.type] || '📦' }}</span>
        <div class="flex-1 min-w-0">
          <div class="font-medium text-sm text-gray-800 truncate">{{ d.title }}</div>
          <div class="flex gap-1 mt-1">
            <span class="tag text-xs" :class="{'tag-purple': d.type === 'url', 'tag-blue': d.type === 'pdf', 'tag-green': d.type === 'word'}">{{ typeLabel[d.type] || d.type }}</span>
            <span v-for="tag in d.tags?.slice(0, 3)" :key="tag" class="tag-blue text-xs">{{ tag }}</span>
          </div>
          <div class="text-xs text-gray-400 mt-1">{{ d.created_at?.slice(0, 10) }}</div>
        </div>
        <button @click.stop="del(d.id)" class="opacity-0 group-hover:opacity-100 text-gray-400 hover:text-red-500 text-xs mt-1">删除</button>
      </div>
    </div>
    <div v-if="docs.length === 0" class="card p-12 text-center text-gray-400 text-sm">知识库为空，添加 URL 或上传文档开始</div>
  </div>
</template>
