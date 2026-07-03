<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { learningsApi } from '../api'

const learnings = ref<any[]>([])
const showForm = ref(false)
const form = ref({ title: '', content: '', category: 'other', source_url: '', tags: '' })
const filter = ref('')

onMounted(() => load())
async function load() {
  const { data } = await learningsApi.list(filter.value || undefined)
  learnings.value = data
}
async function create() {
  if (!form.value.title) return
  await learningsApi.create({ ...form.value, tags: form.value.tags.split(',').map(s => s.trim()).filter(Boolean) })
  form.value = { title: '', content: '', category: 'other', source_url: '', tags: '' }
  showForm.value = false
  load()
}
async function changeStatus(item: any, status: string) { await learningsApi.update(item.id, { status }); load() }
async function del(id: string) { if (!confirm('确认删除？')) return; await learningsApi.delete(id); load() }

const catLabel: Record<string, string> = { tech: '技术', business: '商业', language: '语言', other: '其他' }
</script>

<template>
  <div class="max-w-4xl mx-auto">
    <div class="flex items-center justify-between mb-6">
      <h1 class="text-2xl font-semibold text-gray-800">学习管理</h1>
      <div class="flex gap-2">
        <select v-model="filter" @change="load" class="input w-auto text-sm">
          <option value="">全部分类</option>
          <option value="tech">技术</option><option value="business">商业</option><option value="language">语言</option><option value="other">其他</option>
        </select>
        <button @click="showForm = !showForm" class="btn-primary text-sm">+ 记录学习</button>
      </div>
    </div>

    <div v-if="showForm" class="card p-4 mb-4 space-y-3">
      <input v-model="form.title" placeholder="学习主题" class="input text-sm" @keydown.enter="create" />
      <textarea v-model="form.content" placeholder="笔记内容（Markdown）" class="input text-sm" rows="3" />
      <div class="flex gap-2">
        <select v-model="form.category" class="input w-auto text-sm"><option value="tech">技术</option><option value="business">商业</option><option value="language">语言</option><option value="other">其他</option></select>
        <input v-model="form.source_url" placeholder="来源链接（可选）" class="input text-sm flex-1" />
      </div>
      <input v-model="form.tags" placeholder="标签，逗号分隔" class="input text-sm" />
      <button @click="create" class="btn-primary text-sm">添加</button>
    </div>

    <div class="grid grid-cols-2 gap-4">
      <div v-for="l in learnings" :key="l.id" class="card p-4 group">
        <div class="flex items-start justify-between mb-2">
          <h3 class="font-medium text-gray-800 text-sm">{{ l.title }}</h3>
          <span :class="l.status === 'done' ? 'tag-green' : l.status === 'learning' ? 'tag-amber' : 'tag-blue'">{{ l.status === 'done' ? '已完成' : l.status === 'learning' ? '学习中' : '计划中' }}</span>
        </div>
        <p v-if="l.content" class="text-xs text-gray-500 line-clamp-2 mb-2">{{ l.content }}</p>
        <div class="flex items-center gap-2 text-xs text-gray-400">
          <span>{{ catLabel[l.category] || l.category }}</span>
          <span v-if="l.time_spent_minutes">· {{ Math.round(l.time_spent_minutes / 60 * 10) / 10 }}h</span>
          <span v-if="l.source_url" class="truncate">· <a :href="l.source_url" target="_blank" class="text-amber-600 hover:underline">来源</a></span>
        </div>
        <div class="flex gap-1 mt-1" v-if="l.tags?.length">
          <span v-for="tag in l.tags" :key="tag" class="tag-blue text-xs">{{ tag }}</span>
        </div>
        <div class="flex gap-2 mt-3 opacity-0 group-hover:opacity-100 transition-opacity">
          <button v-if="l.status !== 'learning'" @click="changeStatus(l, 'learning')" class="text-xs text-amber-600 hover:underline">开始学习</button>
          <button v-if="l.status !== 'done'" @click="changeStatus(l, 'done')" class="text-xs text-green-600 hover:underline">完成</button>
          <button @click="del(l.id)" class="text-xs text-red-500 hover:underline ml-auto">删除</button>
        </div>
      </div>
    </div>
    <div v-if="learnings.length === 0" class="card p-12 text-center text-gray-400 text-sm">暂无学习记录</div>
  </div>
</template>
