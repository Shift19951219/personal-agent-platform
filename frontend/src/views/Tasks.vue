<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { tasksApi } from '../api'

const tasks = ref<any[]>([])
const showForm = ref(false)
const form = ref({ title: '', description: '', priority: 'medium', tags: '' })
const filter = ref('')

onMounted(() => load())

async function load() {
  const { data } = await tasksApi.list(filter.value || undefined)
  tasks.value = data
}

async function create() {
  if (!form.value.title) return
  await tasksApi.create({ ...form.value, tags: form.value.tags.split(',').map((s: string) => s.trim()).filter(Boolean) })
  form.value = { title: '', description: '', priority: 'medium', tags: '' }
  showForm.value = false
  load()
}

async function changeStatus(task: any, status: string) {
  await tasksApi.update(task.id, { status })
  load()
}

async function del(id: string) {
  if (!confirm('确认删除？')) return
  await tasksApi.delete(id)
  load()
}

const statusLabel: Record<string, string> = { todo: '待办', doing: '进行中', done: '已完成' }
const priorityColor: Record<string, string> = { low: 'tag-green', medium: 'tag-amber', high: 'tag bg-red-50 text-red-700' }
</script>

<template>
  <div class="max-w-4xl mx-auto">
    <div class="flex items-center justify-between mb-6">
      <h1 class="text-2xl font-semibold text-gray-800">工作管理</h1>
      <div class="flex gap-2">
        <select v-model="filter" @change="load" class="input w-auto text-sm">
          <option value="">全部</option>
          <option value="todo">待办</option>
          <option value="doing">进行中</option>
          <option value="done">已完成</option>
        </select>
        <button @click="showForm = !showForm" class="btn-primary text-sm">+ 新建任务</button>
      </div>
    </div>

    <div v-if="showForm" class="card p-4 mb-4 space-y-3">
      <input v-model="form.title" placeholder="任务标题" class="input text-sm" @keydown.enter="create" />
      <input v-model="form.description" placeholder="描述（可选）" class="input text-sm" />
      <div class="flex gap-2">
        <select v-model="form.priority" class="input w-auto text-sm"><option value="low">低优先级</option><option value="medium">中优先级</option><option value="high">高优先级</option></select>
        <input v-model="form.tags" placeholder="标签，逗号分隔" class="input text-sm flex-1" />
        <button @click="create" class="btn-primary text-sm">添加</button>
      </div>
    </div>

    <div v-if="tasks.length === 0" class="card p-12 text-center text-gray-400 text-sm">
      暂无任务，点击上方按钮创建
    </div>

    <div class="space-y-2">
      <div v-for="t in tasks" :key="t.id" class="card p-4 flex items-center gap-4 group">
        <div class="flex gap-1">
          <button v-if="t.status !== 'todo'" @click="changeStatus(t, 'todo')" class="w-6 h-6 rounded border-2 border-warm-300 hover:border-amber-400 transition-colors" title="退回待办" />
          <button v-if="t.status === 'todo'" @click="changeStatus(t, 'doing')" class="w-6 h-6 rounded-full border-2 border-amber-400 bg-amber-100 flex items-center justify-center" title="开始做">
            <svg class="w-3 h-3 text-amber-600" fill="currentColor" viewBox="0 0 24 24"><path d="M8 5v14l11-7z"/></svg>
          </button>
          <button v-if="t.status === 'doing'" @click="changeStatus(t, 'done')" class="w-6 h-6 rounded-full border-2 border-green-400 bg-green-100 flex items-center justify-center" title="完成">
            <svg class="w-3 h-3 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="3" d="M5 13l4 4L19 7"/></svg>
          </button>
          <span v-if="t.status === 'done'" class="w-6 h-6 rounded-full bg-green-500 flex items-center justify-center"><svg class="w-3 h-3 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="3" d="M5 13l4 4L19 7"/></svg></span>
        </div>
        <div class="flex-1 min-w-0">
          <div class="flex items-center gap-2">
            <span :class="t.status === 'done' ? 'line-through text-gray-400' : 'text-gray-800'" class="font-medium text-sm">{{ t.title }}</span>
            <span :class="priorityColor[t.priority]" class="text-xs">{{ t.priority === 'high' ? '高' : t.priority === 'medium' ? '中' : '低' }}</span>
          </div>
          <div class="flex gap-1 mt-1" v-if="t.tags?.length">
            <span v-for="tag in t.tags" :key="tag" class="tag-blue text-xs">{{ tag }}</span>
          </div>
        </div>
        <div class="flex items-center gap-2 opacity-0 group-hover:opacity-100 transition-opacity">
          <span class="text-xs text-gray-400">{{ statusLabel[t.status] }}</span>
          <span v-if="t.time_spent_minutes" class="text-xs text-gray-400">{{ Math.round(t.time_spent_minutes / 60 * 10) / 10 }}h</span>
          <button @click="del(t.id)" class="text-gray-400 hover:text-red-500 text-xs">删除</button>
        </div>
      </div>
    </div>
  </div>
</template>
