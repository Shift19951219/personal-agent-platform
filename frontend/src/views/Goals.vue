<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { goalsApi } from '../api'

const goals = ref<any[]>([])
const showForm = ref(false)
const form = ref({ title: '', description: '', type: 'work', target_metric: 100, start_date: '', end_date: '' })

onMounted(load)
async function load() { const { data } = await goalsApi.list(); goals.value = data }

async function create() {
  if (!form.value.title || !form.value.start_date || !form.value.end_date) return
  await goalsApi.create(form.value)
  form.value = { title: '', description: '', type: 'work', target_metric: 100, start_date: '', end_date: '' }
  showForm.value = false
  load()
}

async function updateProgress(g: any, val: number) {
  await goalsApi.update(g.id, { current_value: val })
  load()
}

async function complete(g: any) { await goalsApi.update(g.id, { status: 'completed' }); load() }
async function del(id: string) { if (!confirm('确认删除？')) return; await goalsApi.delete(id); load() }
</script>

<template>
  <div class="max-w-4xl mx-auto min-h-full pb-8">
    <div class="page-header">
      <h1 class="page-title">目标管理</h1>
      <button @click="showForm = !showForm" class="btn-primary">+ 新建目标</button>
    </div>

    <div v-if="showForm" class="card p-5 mb-6 space-y-4">
      <input v-model="form.title" placeholder="目标标题" class="input" />
      <input v-model="form.description" placeholder="描述（可选）" class="input" />
      <div class="flex gap-3 flex-wrap">
        <select v-model="form.type" class="input w-auto"><option value="work">工作目标</option><option value="learn">学习目标</option></select>
        <input v-model.number="form.target_metric" type="number" placeholder="目标值" class="input w-28" />
        <input v-model="form.start_date" type="date" class="input w-36" />
        <input v-model="form.end_date" type="date" class="input w-36" />
      </div>
      <button @click="create" class="btn-primary">添加</button>
    </div>

    <div v-if="goals.length === 0" class="empty-state">
      <div class="empty-state-icon">
        <svg class="w-7 h-7 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M13 10V3L4 14h7v7l9-11h-7z" /></svg>
      </div>
      <h3 class="empty-state-title">暂无目标</h3>
      <p class="empty-state-desc">设定一个工作或学习目标开始追踪</p>
    </div>

    <div class="space-y-4">
      <div v-for="g in goals" :key="g.id" class="card p-5 group hover:border-amber-200">
        <div class="flex items-start justify-between mb-3">
          <div class="flex-1 min-w-0">
            <div class="flex items-center gap-2">
              <h3 class="font-medium text-gray-800">{{ g.title }}</h3>
              <span :class="g.type === 'work' ? 'tag-amber' : 'tag-purple'">{{ g.type === 'work' ? '工作' : '学习' }}</span>
            </div>
            <p v-if="g.description" class="text-sm text-gray-500 mt-1">{{ g.description }}</p>
          </div>
        </div>
        <div class="mt-1">
          <div class="flex justify-between text-xs text-gray-500 mb-1.5">
            <span>进度：{{ g.current_value }} / {{ g.target_metric }}</span>
            <span>{{ Math.round(g.current_value / g.target_metric * 100) }}%</span>
          </div>
          <div class="h-2.5 bg-warm-100 rounded-full overflow-hidden">
            <div class="h-full rounded-full transition-all duration-500"
              :class="g.type === 'work' ? 'bg-amber-400' : 'bg-purple-400'"
              :style="{ width: Math.min(g.current_value / g.target_metric * 100, 100) + '%' }" />
          </div>
        </div>
        <div class="flex items-center gap-2 mt-4 pt-3 border-t border-warm-100">
          <input v-model.number="g._progress" type="number" :placeholder="String(g.current_value)" class="input w-24 text-xs" />
          <button @click="updateProgress(g, g._progress || g.current_value)" class="text-xs text-amber-600 hover:underline font-medium">更新进度</button>
          <button v-if="g.status === 'active'" @click="complete(g)" class="text-xs text-green-600 hover:underline font-medium ml-auto">标记完成</button>
          <button @click="del(g.id)" class="text-xs text-gray-400 hover:text-red-500 hover:underline">删除</button>
          <span class="text-xs text-gray-400">{{ g.start_date?.slice(0,10) }} ~ {{ g.end_date?.slice(0,10) }}</span>
        </div>
      </div>
    </div>
  </div>
</template>
