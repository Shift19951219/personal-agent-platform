<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { reportsApi } from '../api'

const reports = ref<any[]>([])
const searchQuery = ref('')
const activeFilter = ref('')
const editing = ref<{ id: string; content: string } | null>(null)
const showGenerate = ref(false)

onMounted(load)
async function load() { const { data } = await reportsApi.list(); reports.value = data }

async function generate(type: string) {
  showGenerate.value = false
  const { data } = await reportsApi.generate(type)
  reports.value.unshift(data)
}

async function startEdit(r: any) { editing.value = { id: r.id, content: r.content } }

async function saveEdit() {
  if (!editing.value) return
  await reportsApi.update(editing.value.id, editing.value.content)
  editing.value = null
  load()
}

async function del(id: string) { if (!confirm('确认删除？')) return; await reportsApi.delete(id); load() }

const typeLabel: Record<string, string> = { daily: '日报', weekly: '周报', monthly: '月报', yearly: '年报' }

const filterOptions = [
  { key: '', label: '全部' },
  { key: 'daily', label: '日报' },
  { key: 'weekly', label: '周报' },
  { key: 'monthly', label: '月报' },
  { key: 'yearly', label: '年报' },
]

const filteredReports = computed(() => {
  let result = reports.value
  if (activeFilter.value) {
    result = result.filter(r => r.type === activeFilter.value)
  }
  if (searchQuery.value.trim()) {
    const q = searchQuery.value.trim().toLowerCase()
    result = result.filter(r =>
      (r.content || '').toLowerCase().includes(q) ||
      (r.type || '').includes(q)
    )
  }
  return result
})
</script>

<template>
  <div class="max-w-4xl mx-auto min-h-full pb-8">
    <div class="page-header">
      <h1 class="page-title">报告中心</h1>
      <div class="relative">
        <button @click="showGenerate = !showGenerate" class="btn-primary">+ 生成报告</button>
        <div v-if="showGenerate" class="absolute right-0 top-full mt-1.5 bg-white border border-warm-200 rounded-lg shadow-lg py-1 min-w-[140px] z-10">
          <button @click="generate('daily')" class="block w-full text-left px-4 py-2.5 text-sm hover:bg-warm-50">📝 生成日报</button>
          <button @click="generate('weekly')" class="block w-full text-left px-4 py-2.5 text-sm hover:bg-warm-50">🗓 生成周报</button>
          <button @click="generate('monthly')" class="block w-full text-left px-4 py-2.5 text-sm hover:bg-warm-50">📆 生成月报</button>
          <button @click="generate('yearly')" class="block w-full text-left px-4 py-2.5 text-sm hover:bg-warm-50">📊 生成年报</button>
        </div>
      </div>
    </div>

    <div class="flex flex-col sm:flex-row gap-3 mb-6">
      <div class="flex-1">
        <input v-model="searchQuery" placeholder="搜索报告内容..." class="input" />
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
            {{ reports.filter(r => r.type === opt.key).length }}
          </span>
        </button>
      </div>
    </div>

    <div v-if="filteredReports.length === 0" class="empty-state">
      <div class="empty-state-icon">
        <svg class="w-7 h-7 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M9 17v-2m3 2v-4m3 4v-6m2 10H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" /></svg>
      </div>
      <h3 class="empty-state-title">{{ reports.length === 0 ? '暂无报告' : '没有匹配的报告' }}</h3>
      <p class="empty-state-desc">{{ reports.length === 0 ? '点击上方按钮自动生成周报、月报或年报' : '试试其他筛选条件' }}</p>
    </div>

    <div class="space-y-4">
      <div v-for="r in filteredReports" :key="r.id" class="card p-6 group hover:border-amber-200">
        <div class="flex items-center justify-between mb-4">
          <div class="flex items-center gap-3">
            <span class="w-10 h-10 rounded-xl flex items-center justify-center text-xl"
              :class="r.type === 'daily' ? 'bg-purple-50' : r.type === 'weekly' ? 'bg-amber-50' : r.type === 'monthly' ? 'bg-blue-50' : 'bg-green-50'">
              {{ r.type === 'daily' ? '📝' : r.type === 'weekly' ? '🗓' : r.type === 'monthly' ? '📆' : '📊' }}
            </span>
            <div>
              <span class="font-medium text-gray-800">{{ typeLabel[r.type] || r.type }}</span>
              <span class="text-sm text-gray-400 ml-2">{{ r.period_start?.slice(0,10) }} ~ {{ r.period_end?.slice(0,10) }}</span>
            </div>
          </div>
          <div class="flex gap-2 opacity-0 group-hover:opacity-100 transition-opacity">
            <button v-if="!editing || editing.id !== r.id" @click="startEdit(r)" class="text-xs text-gray-400 hover:text-amber-600 px-2 py-1 rounded hover:bg-amber-50">编辑</button>
            <button @click="del(r.id)" class="text-xs text-gray-400 hover:text-red-500 px-2 py-1 rounded hover:bg-red-50">删除</button>
          </div>
        </div>

        <div v-if="editing && editing.id === r.id" class="space-y-3">
          <textarea v-model="editing.content" class="input font-mono" rows="15" />
          <div class="flex gap-2">
            <button @click="saveEdit" class="btn-primary">保存</button>
            <button @click="editing = null" class="btn-ghost">取消</button>
          </div>
        </div>

        <div v-else class="text-sm text-gray-700 whitespace-pre-wrap leading-7">{{ r.content }}</div>

        <div class="text-xs text-gray-400 mt-4 pt-3 border-t border-warm-100">
          生成时间：{{ r.generated_at?.slice(0,16)?.replace('T', ' ') }}
        </div>
      </div>
    </div>
  </div>
</template>
