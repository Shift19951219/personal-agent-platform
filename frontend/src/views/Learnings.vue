<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { learningsApi } from '../api'
import DocxViewer from '../components/DocxViewer.vue'

const learnings = ref<any[]>([])
const showForm = ref(false)
const form = ref({ title: '', content: '', category: 'other', source_url: '', tags: '' })
const formFile = ref<File | null>(null)
const searchQuery = ref('')
const activeFilter = ref('')
const expandedId = ref<string | null>(null)
const preview = ref<{ src: string; filename: string } | null>(null)

onMounted(() => load())
async function load() {
  const { data } = await learningsApi.list()
  learnings.value = data
}
async function create() {
  if (!form.value.title) return
  await learningsApi.create({
    title: form.value.title,
    content: form.value.content,
    category: form.value.category,
    source_url: form.value.source_url,
    tags: form.value.tags.split(',').map((s: string) => s.trim()).filter(Boolean),
  }, formFile.value || undefined)
  form.value = { title: '', content: '', category: 'other', source_url: '', tags: '' }
  formFile.value = null
  showForm.value = false
  load()
}

function onFileChange(e: Event) {
  formFile.value = (e.target as HTMLInputElement).files?.[0] || null
}
async function changeStatus(item: any, status: string) { await learningsApi.update(item.id, { status }); load() }
async function del(id: string) { if (!confirm('确认删除？')) return; await learningsApi.delete(id); load() }

const catLabel: Record<string, string> = { tech: '技术', business: '商业', language: '语言', other: '其他' }

const filterOptions = [
  { key: '', label: '全部' },
  { key: 'planning', label: '计划中' },
  { key: 'learning', label: '学习中' },
  { key: 'done', label: '已完成' },
]

const catOptions = [
  { key: '', label: '全部分类' },
  { key: 'tech', label: '技术' },
  { key: 'business', label: '商业' },
  { key: 'language', label: '语言' },
  { key: 'other', label: '其他' },
]

const filteredLearnings = computed(() => {
  let result = learnings.value
  if (activeFilter.value) {
    result = result.filter(l => l.status === activeFilter.value)
  }
  if (searchQuery.value.trim()) {
    const q = searchQuery.value.trim().toLowerCase()
    result = result.filter(l =>
      l.title.toLowerCase().includes(q) ||
      (l.content || '').toLowerCase().includes(q) ||
      (l.tags || []).some((tag: string) => tag.toLowerCase().includes(q))
    )
  }
  return result
})
</script>

<template>
  <div class="max-w-5xl mx-auto min-h-full pb-8">
    <div class="page-header">
      <h1 class="page-title">学习管理</h1>
      <button @click="showForm = !showForm" class="btn-primary">+ 记录学习</button>
    </div>

    <div v-if="showForm" class="card p-5 mb-6 space-y-4">
      <input v-model="form.title" placeholder="学习主题" class="input" @keydown.enter="create" />
      <textarea v-model="form.content" placeholder="笔记内容（Markdown）" class="input" rows="3" />
      <div class="flex gap-3">
        <select v-model="form.category" class="input w-auto"><option value="tech">技术</option><option value="business">商业</option><option value="language">语言</option><option value="other">其他</option></select>
        <input v-model="form.source_url" placeholder="来源链接（可选）" class="input flex-1" />
      </div>
      <input v-model="form.tags" placeholder="标签，逗号分隔" class="input" />
      <div>
        <label class="text-sm text-gray-500 mb-1 block">附件（可选）</label>
        <input type="file" class="text-sm text-gray-600" @change="onFileChange" />
        <span v-if="formFile" class="text-xs text-gray-400 ml-2">{{ formFile.name }}</span>
      </div>
      <button @click="create" class="btn-primary">添加</button>
    </div>

    <div class="flex flex-col sm:flex-row gap-3 mb-6">
      <div class="flex-1">
        <input v-model="searchQuery" placeholder="标题、内容、标签..." class="input" />
      </div>
      <div class="flex gap-2 flex-wrap">
        <button v-for="opt in filterOptions" :key="opt.key"
          @click="activeFilter = activeFilter === opt.key ? '' : opt.key"
          class="px-4 py-1.5 rounded-lg text-sm font-medium transition-all duration-200 border whitespace-nowrap"
          :class="activeFilter === opt.key
            ? 'bg-gray-800 text-white border-gray-800 shadow-sm'
            : 'bg-white text-gray-600 border-gray-200 hover:border-gray-300 hover:bg-gray-50'">
          {{ opt.label }}
          <span v-if="opt.key" class="ml-1.5 text-xs px-1.5 py-0.5 rounded-full"
            :class="activeFilter === opt.key ? 'bg-white/20 text-white' : 'bg-gray-100 text-gray-500'">
            {{ learnings.filter(l => l.status === opt.key).length }}
          </span>
        </button>
      </div>
    </div>

    <div v-if="filteredLearnings.length === 0" class="empty-state">
      <div class="empty-state-icon">
        <svg class="w-7 h-7 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" /></svg>
      </div>
      <h3 class="empty-state-title">{{ learnings.length === 0 ? '暂无学习记录' : '没有匹配的学习记录' }}</h3>
      <p class="empty-state-desc">{{ learnings.length === 0 ? '记录你的学习过程和笔记' : '试试其他筛选条件' }}</p>
    </div>

    <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
      <div v-for="l in filteredLearnings" :key="l.id" class="card p-5 group hover:border-amber-200 cursor-pointer" @click="expandedId = expandedId === l.id ? null : l.id">
        <div class="flex items-start justify-between mb-3">
          <h3 class="font-medium text-gray-800">{{ l.title }}</h3>
          <span :class="l.status === 'done' ? 'tag-green' : l.status === 'learning' ? 'tag-amber' : 'tag-blue'">{{ l.status === 'done' ? '已完成' : l.status === 'learning' ? '学习中' : '计划中' }}</span>
        </div>
        <p v-if="l.content && expandedId !== l.id" class="text-sm text-gray-500 line-clamp-2 mb-3 leading-relaxed">{{ l.content }}</p>
        <div v-if="expandedId === l.id" class="text-sm text-gray-700 whitespace-pre-wrap leading-7 mb-3">{{ l.content || '(无内容)' }}</div>
        <div v-if="l.file_path && expandedId === l.id" class="text-sm text-gray-500 mb-2 flex items-center gap-2">
          <span class="text-gray-600">📎 {{ l.file_path.split('/').pop()?.replace(/^[a-f0-9-]+_/, '') }}</span>
          <button @click.stop="preview = { src: '/api/files/' + l.file_path.split('/').pop(), filename: l.file_path.split('/').pop()?.replace(/^[a-f0-9-]+_/, '') || '' }" class="text-xs text-amber-600 hover:underline">在线预览</button>
          <a :href="'/api/files/' + l.file_path.split('/').pop()" download class="text-xs text-gray-400 hover:underline">⬇ 下载</a>
        </div>
        <div class="flex items-center gap-2 text-xs text-gray-400 flex-wrap">
          <span class="bg-warm-50 px-2 py-0.5 rounded">{{ catLabel[l.category] || l.category }}</span>
          <span v-if="l.time_spent_minutes">· {{ Math.round(l.time_spent_minutes / 60 * 10) / 10 }}h</span>
          <span v-if="l.source_url">· <a :href="l.source_url" target="_blank" class="text-amber-600 hover:underline" @click.stop>来源</a></span>
        </div>
        <div v-if="l.tags?.length" class="flex gap-1.5 mt-2">
          <span v-for="tag in l.tags" :key="tag" class="tag-blue">{{ tag }}</span>
        </div>
        <div class="flex gap-3 mt-4 pt-3 border-t border-warm-100 opacity-0 group-hover:opacity-100 transition-opacity" @click.stop>
          <button v-if="l.status !== 'learning'" @click="changeStatus(l, 'learning')" class="text-xs text-amber-600 hover:underline font-medium">开始学习</button>
          <button v-if="l.status !== 'done'" @click="changeStatus(l, 'done')" class="text-xs text-green-600 hover:underline font-medium">完成</button>
          <button @click="del(l.id)" class="text-xs text-red-500 hover:underline ml-auto font-medium">删除</button>
        </div>
      </div>
    </div>

    <DocxViewer :src="preview?.src || ''" :visible="!!preview" :filename="preview?.filename || ''" @close="preview = null" />
  </div>
</template>
