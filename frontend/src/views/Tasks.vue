<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { tasksApi } from '../api'

const tasks = ref<any[]>([])
const showForm = ref(false)
const form = ref({ title: '', description: '', priority: 'medium', tags: '', due_date: '' })
const activeFilter = ref('')
const searchQuery = ref('')
const editingId = ref<string | null>(null)
const editForm = ref({ title: '', description: '', priority: '', due_date: '', time_spent_minutes: 0 })
const expandedId = ref<string | null>(null)

onMounted(() => load())

async function load() {
  const { data } = await tasksApi.list()
  tasks.value = data
}

async function create() {
  if (!form.value.title) return
  await tasksApi.create({
    ...form.value,
    due_date: form.value.due_date ? form.value.due_date : null,
    tags: form.value.tags.split(',').map((s: string) => s.trim()).filter(Boolean)
  })
  form.value = { title: '', description: '', priority: 'medium', tags: '', due_date: '' }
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

function startEdit(t: any) {
  editingId.value = t.id
  editForm.value = { title: t.title, description: t.description || '', priority: t.priority, due_date: t.due_date || '', time_spent_minutes: t.time_spent_minutes || 0 }
}

async function saveEdit(t: any) {
  if (!editForm.value.title.trim()) return
  const changed: Record<string, any> = {}
  if (editForm.value.title !== t.title) changed.title = editForm.value.title
  if (editForm.value.description !== (t.description || '')) changed.description = editForm.value.description
  if (editForm.value.priority !== t.priority) changed.priority = editForm.value.priority
  if (editForm.value.due_date !== (t.due_date?.slice(0,10) || '')) changed.due_date = editForm.value.due_date || null
  if (editForm.value.time_spent_minutes !== (t.time_spent_minutes || 0)) changed.time_spent_minutes = editForm.value.time_spent_minutes
  if (Object.keys(changed).length) {
    await tasksApi.update(t.id, changed)
    load()
  }
  editingId.value = null
}

function cancelEdit() {
  editingId.value = null
}

function toggleExpand(id: string) {
  expandedId.value = expandedId.value === id ? null : id
}

function setFilter(status: string) {
  activeFilter.value = activeFilter.value === status ? '' : status
}

const statusLabel: Record<string, string> = { todo: '待办', doing: '进行中', done: '已完成' }
const priorityLabel: Record<string, string> = { low: '低', medium: '中', high: '高' }
const priorityColor: Record<string, string> = { low: 'tag-green', medium: 'tag-amber', high: 'tag-red' }

const filterOptions = [
  { key: '', label: '全部' },
  { key: 'todo', label: '待办' },
  { key: 'doing', label: '进行中' },
  { key: 'done', label: '已完成' },
]

const filteredTasks = computed(() => {
  let result = tasks.value
  if (activeFilter.value) {
    result = result.filter(t => t.status === activeFilter.value)
  }
  if (searchQuery.value.trim()) {
    const q = searchQuery.value.trim().toLowerCase()
    result = result.filter(t =>
      t.title.toLowerCase().includes(q) ||
      (t.description || '').toLowerCase().includes(q) ||
      (t.tags || []).some((tag: string) => tag.toLowerCase().includes(q))
    )
  }
  return result
})
</script>

<template>
  <div class="max-w-4xl mx-auto min-h-full pb-8">
    <div class="page-header">
      <h1 class="page-title">工作管理</h1>
      <button @click="showForm = !showForm" class="btn-primary">+ 新建任务</button>
    </div>

    <div v-if="showForm" class="card p-5 mb-6 space-y-4">
      <input v-model="form.title" placeholder="任务标题" class="input" @keydown.enter="create" />
      <input v-model="form.description" placeholder="副标题 / 描述（可选）" class="input" />
      <div class="flex gap-3 flex-wrap">
        <select v-model="form.priority" class="input w-auto"><option value="low">低优先级</option><option value="medium">中优先级</option><option value="high">高优先级</option></select>
        <input v-model="form.due_date" type="date" class="input w-40" />
        <input v-model="form.tags" placeholder="标签，逗号分隔" class="input flex-1" />
        <button @click="create" class="btn-primary px-5">添加</button>
      </div>
    </div>

    <div class="flex flex-col sm:flex-row gap-3 mb-6">
      <div class="flex-1">
        <input v-model="searchQuery" placeholder="标题、描述、标签..." class="input" />
      </div>
      <div class="flex gap-2 flex-wrap">
        <button v-for="opt in filterOptions" :key="opt.key"
          @click="setFilter(opt.key)"
          class="px-4 py-1.5 rounded-lg text-sm font-medium transition-all duration-200 border whitespace-nowrap"
          :class="activeFilter === opt.key
            ? 'bg-gray-800 text-white border-gray-800 shadow-sm'
            : 'bg-white text-gray-600 border-gray-200 hover:border-gray-300 hover:bg-gray-50'">
          {{ opt.label }}
          <span v-if="opt.key" class="ml-1.5 text-xs px-1.5 py-0.5 rounded-full"
            :class="activeFilter === opt.key ? 'bg-white/20 text-white' : 'bg-gray-100 text-gray-500'">
            {{ tasks.filter(t => t.status === opt.key).length }}
          </span>
        </button>
      </div>
    </div>

    <div v-if="tasks.length === 0 && !activeFilter" class="empty-state">
      <div class="empty-state-icon">
        <svg class="w-7 h-7 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-6 9l2 2 4-4" /></svg>
      </div>
      <h3 class="empty-state-title">暂无任务</h3>
      <p class="empty-state-desc">点击上方按钮创建第一个任务</p>
    </div>

    <div v-if="tasks.length > 0 && filteredTasks.length === 0" class="empty-state">
      <div class="empty-state-icon">
        <svg class="w-7 h-7 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-6 9l2 2 4-4" /></svg>
      </div>
      <h3 class="empty-state-title">没有匹配的任务</h3>
      <p class="empty-state-desc">试试其他筛选条件</p>
    </div>

    <div class="space-y-3">
      <div v-for="t in filteredTasks" :key="t.id"
        class="card overflow-hidden transition-all duration-200"
        :class="t.status === 'done' ? 'opacity-70' : ''">

        <div class="p-4 flex items-start gap-3">
          <button v-if="t.status === 'todo'" @click="changeStatus(t, 'doing')"
            class="w-6 h-6 rounded-full border-2 border-amber-400 mt-0.5 shrink-0 hover:bg-amber-100 transition-colors" title="开始做">
            <svg class="w-3 h-3 text-amber-500 mx-auto" fill="currentColor" viewBox="0 0 24 24"><path d="M8 5v14l11-7z"/></svg>
          </button>
          <button v-if="t.status === 'doing'" @click="changeStatus(t, 'done')"
            class="w-6 h-6 rounded-full border-2 border-green-400 bg-green-50 mt-0.5 shrink-0 hover:bg-green-100 transition-colors" title="完成">
            <svg class="w-3 h-3 text-green-500 mx-auto" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="3" d="M5 13l4 4L19 7"/></svg>
          </button>
          <button v-if="t.status === 'done'" @click="changeStatus(t, 'todo')"
            class="w-6 h-6 rounded-full bg-green-500 mt-0.5 shrink-0 hover:bg-green-600 transition-colors flex items-center justify-center" title="退回待办">
            <svg class="w-3 h-3 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="3" d="M4 4v6h6M20 20v-6h-6"/></svg>
          </button>

          <div class="flex-1 min-w-0 cursor-pointer" @click="toggleExpand(t.id)">
            <template v-if="editingId === t.id">
              <input v-model="editForm.title" class="input font-medium mb-1" @keydown.enter="saveEdit(t)" @click.stop />
              <input v-model="editForm.description" class="input text-sm" placeholder="副标题" @click.stop />
              <div class="flex gap-2 mt-2 flex-wrap" @click.stop>
                <select v-model="editForm.priority" class="input w-auto text-xs">
                  <option value="low">低</option><option value="medium">中</option><option value="high">高</option>
                </select>
                <input v-model="editForm.due_date" type="date" class="input w-36 text-xs" />
                <input v-model.number="editForm.time_spent_minutes" type="number" class="input w-24 text-xs" placeholder="工时(分)" />
                <button @click="saveEdit(t)" class="btn-primary text-xs px-3">保存</button>
                <button @click="cancelEdit" class="btn-ghost text-xs px-3">取消</button>
              </div>
            </template>
            <template v-else>
              <div class="flex items-center gap-2">
                <span :class="t.status === 'done' ? 'line-through text-gray-400' : 'text-gray-800'" class="font-medium">{{ t.title }}</span>
                <span :class="priorityColor[t.priority]">{{ priorityLabel[t.priority] }}</span>
              </div>
              <div v-if="t.description" class="text-sm text-gray-500 mt-0.5">{{ t.description }}</div>
              <div v-if="t.tags?.length" class="flex gap-1.5 mt-1.5">
                <span v-for="tag in t.tags" :key="tag" class="tag-blue text-xs">{{ tag }}</span>
              </div>
            </template>
          </div>

          <div class="flex items-center gap-2 shrink-0">
            <button v-if="editingId !== t.id" @click="startEdit(t)" class="text-gray-400 hover:text-amber-600 text-xs px-1.5 py-1 rounded hover:bg-amber-50 transition-colors" title="编辑">✏️</button>
            <button @click="toggleExpand(t.id)"
              class="text-gray-400 hover:text-gray-600 text-xs px-1.5 py-1 rounded hover:bg-warm-100 transition-colors"
              :class="expandedId === t.id ? 'text-gray-600' : ''">
              <svg class="w-4 h-4 transition-transform" :class="expandedId === t.id ? 'rotate-180' : ''" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"/></svg>
            </button>
          </div>
        </div>

        <transition name="fade">
          <div v-if="expandedId === t.id" class="border-t border-warm-100 bg-warm-50/50 px-4 py-4 text-sm space-y-3">
            <div class="grid grid-cols-2 gap-x-6 gap-y-2 text-xs">
              <div class="flex items-center gap-2">
                <span class="text-gray-400 w-16">状态</span>
                <span class="flex items-center gap-1.5 text-gray-700">
                  <span class="w-2 h-2 rounded-full" :class="t.status === 'todo' ? 'bg-gray-400' : t.status === 'doing' ? 'bg-amber-400' : 'bg-green-400'" />
                  {{ statusLabel[t.status] }}
                </span>
              </div>
              <div class="flex items-center gap-2">
                <span class="text-gray-400 w-16">优先级</span>
                <span :class="priorityColor[t.priority]">{{ priorityLabel[t.priority] }}</span>
              </div>
              <div v-if="t.time_spent_minutes" class="flex items-center gap-2">
                <span class="text-gray-400 w-16">工时</span>
                <span class="text-gray-700">{{ Math.round(t.time_spent_minutes / 60 * 10) / 10 }} 小时</span>
              </div>
              <div v-if="t.start_date" class="flex items-center gap-2">
                <span class="text-gray-400 w-16">开始日期</span>
                <span class="text-gray-700">{{ t.start_date?.slice(0, 10) }}</span>
              </div>
              <div v-if="t.due_date" class="flex items-center gap-2">
                <span class="text-gray-400 w-16">截止日期</span>
                <span class="text-gray-700">{{ t.due_date?.slice(0, 10) }}</span>
              </div>
              <div v-if="t.completed_at" class="flex items-center gap-2">
                <span class="text-gray-400 w-16">完成时间</span>
                <span class="text-gray-700">{{ t.completed_at?.slice(0, 16)?.replace('T', ' ') }}</span>
              </div>
              <div class="flex items-center gap-2">
                <span class="text-gray-400 w-16">创建时间</span>
                <span class="text-gray-700">{{ t.created_at?.slice(0, 16)?.replace('T', ' ') }}</span>
              </div>
              <div class="flex items-center gap-2">
                <span class="text-gray-400 w-16">更新时间</span>
                <span class="text-gray-700">{{ t.updated_at?.slice(0, 16)?.replace('T', ' ') }}</span>
              </div>
              <div v-if="t.tags?.length" class="flex items-center gap-2 col-span-2">
                <span class="text-gray-400 w-16">标签</span>
                <span class="flex gap-1.5">
                  <span v-for="tag in t.tags" :key="tag" class="tag-blue text-xs">{{ tag }}</span>
                </span>
              </div>
            </div>
            <div class="flex items-center gap-2 pt-2 border-t border-warm-100">
              <button @click="t.status !== 'todo' ? changeStatus(t, 'todo') : null" v-if="t.status !== 'todo'"
                class="text-xs text-gray-400 hover:text-amber-600 px-2 py-1 rounded hover:bg-amber-50 transition-colors">退回待办</button>
              <button @click="changeStatus(t, 'doing')" v-if="t.status === 'todo'"
                class="text-xs text-amber-600 hover:bg-amber-50 px-2 py-1 rounded font-medium transition-colors">开始做</button>
              <button @click="changeStatus(t, 'done')" v-if="t.status === 'doing'"
                class="text-xs text-green-600 hover:bg-green-50 px-2 py-1 rounded font-medium transition-colors">标记完成</button>
              <button @click="del(t.id)" class="text-xs text-red-500 hover:bg-red-50 px-2 py-1 rounded ml-auto transition-colors">删除</button>
            </div>
          </div>
        </transition>
      </div>
    </div>
  </div>
</template>
