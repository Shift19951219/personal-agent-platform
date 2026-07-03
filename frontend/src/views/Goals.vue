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
  <div class="max-w-4xl mx-auto">
    <div class="flex items-center justify-between mb-6">
      <h1 class="text-2xl font-semibold text-gray-800">目标管理</h1>
      <button @click="showForm = !showForm" class="btn-primary text-sm">+ 新建目标</button>
    </div>

    <div v-if="showForm" class="card p-4 mb-4 space-y-3">
      <input v-model="form.title" placeholder="目标标题" class="input text-sm" />
      <input v-model="form.description" placeholder="描述（可选）" class="input text-sm" />
      <div class="flex gap-2">
        <select v-model="form.type" class="input w-auto text-sm"><option value="work">工作目标</option><option value="learn">学习目标</option></select>
        <input v-model.number="form.target_metric" type="number" placeholder="目标值" class="input w-24 text-sm" />
        <input v-model="form.start_date" type="date" class="input text-sm" />
        <input v-model="form.end_date" type="date" class="input text-sm" />
      </div>
      <button @click="create" class="btn-primary text-sm">添加</button>
    </div>

    <div class="space-y-4">
      <div v-for="g in goals" :key="g.id" class="card p-5 group">
        <div class="flex items-start justify-between mb-2">
          <div>
            <h3 class="font-medium text-gray-800">{{ g.title }}</h3>
            <p v-if="g.description" class="text-xs text-gray-500 mt-1">{{ g.description }}</p>
          </div>
          <span :class="g.type === 'work' ? 'tag-amber' : 'tag-purple'">{{ g.type === 'work' ? '工作' : '学习' }}</span>
        </div>
        <div class="mt-3">
          <div class="flex justify-between text-xs text-gray-500 mb-1">
            <span>{{ g.current_value }} / {{ g.target_metric }}</span>
            <span>{{ Math.round(g.current_value / g.target_metric * 100) }}%</span>
          </div>
          <div class="h-2 bg-warm-100 rounded-full overflow-hidden">
            <div class="h-full rounded-full transition-all duration-500"
              :class="g.type === 'work' ? 'bg-amber-400' : 'bg-purple-400'"
              :style="{ width: Math.min(g.current_value / g.target_metric * 100, 100) + '%' }" />
          </div>
        </div>
        <div class="flex items-center gap-2 mt-3">
          <input v-model.number="g._progress" type="number" :placeholder="g.current_value" class="input w-20 text-xs" />
          <button @click="updateProgress(g, g._progress || g.current_value)" class="text-xs text-amber-600 hover:underline">更新进度</button>
          <button v-if="g.status === 'active'" @click="complete(g)" class="text-xs text-green-600 hover:underline ml-auto">完成</button>
          <button @click="del(g.id)" class="text-xs text-red-500 hover:underline">删除</button>
          <span class="text-xs text-gray-400">{{ g.start_date?.slice(0,10) }} ~ {{ g.end_date?.slice(0,10) }}</span>
        </div>
      </div>
    </div>
    <div v-if="goals.length === 0" class="card p-12 text-center text-gray-400 text-sm">暂无目标，设定一个开始吧</div>
  </div>
</template>
