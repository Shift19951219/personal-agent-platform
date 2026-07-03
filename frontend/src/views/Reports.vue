<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { reportsApi } from '../api'

const reports = ref<any[]>([])
const filter = ref('')
const editing = ref<{ id: string; content: string } | null>(null)

onMounted(load)
async function load() { const { data } = await reportsApi.list(filter.value || undefined); reports.value = data }

async function generate(type: string) {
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

const typeLabel: Record<string, string> = { weekly: '周报', monthly: '月报', yearly: '年报' }
</script>

<template>
  <div class="max-w-4xl mx-auto">
    <div class="flex items-center justify-between mb-6">
      <h1 class="text-2xl font-semibold text-gray-800">报告中心</h1>
      <div class="flex gap-2">
        <select v-model="filter" @change="load" class="input w-auto text-sm">
          <option value="">全部</option>
          <option value="weekly">周报</option><option value="monthly">月报</option><option value="yearly">年报</option>
        </select>
        <div class="relative group">
          <button class="btn-primary text-sm">+ 生成报告</button>
          <div class="absolute right-0 top-full mt-1 bg-white border border-warm-200 rounded-lg shadow-lg py-1 hidden group-hover:block z-10">
            <button @click="generate('weekly')" class="block w-full text-left px-4 py-2 text-sm hover:bg-warm-50">生成周报</button>
            <button @click="generate('monthly')" class="block w-full text-left px-4 py-2 text-sm hover:bg-warm-50">生成月报</button>
            <button @click="generate('yearly')" class="block w-full text-left px-4 py-2 text-sm hover:bg-warm-50">生成年报</button>
          </div>
        </div>
      </div>
    </div>

    <div class="space-y-4">
      <div v-for="r in reports" :key="r.id" class="card p-5 group">
        <div class="flex items-center justify-between mb-3">
          <div>
            <span class="font-medium text-gray-800">{{ typeLabel[r.type] || r.type }}</span>
            <span class="text-sm text-gray-400 ml-2">{{ r.period_start?.slice(0,10) }} ~ {{ r.period_end?.slice(0,10) }}</span>
          </div>
          <div class="flex gap-2 opacity-0 group-hover:opacity-100 transition-opacity">
            <button v-if="!editing || editing.id !== r.id" @click="startEdit(r)" class="text-xs text-gray-400 hover:text-amber-600">编辑</button>
            <button @click="del(r.id)" class="text-xs text-gray-400 hover:text-red-500">删除</button>
          </div>
        </div>

        <div v-if="editing && editing.id === r.id" class="space-y-2">
          <textarea v-model="editing.content" class="input text-sm font-mono" rows="15" />
          <div class="flex gap-2">
            <button @click="saveEdit" class="btn-primary text-sm">保存</button>
            <button @click="editing = null" class="btn-ghost text-sm">取消</button>
          </div>
        </div>

        <div v-else class="prose prose-sm max-w-none">
          <div class="text-sm text-gray-700 whitespace-pre-wrap leading-relaxed">{{ r.content }}</div>
        </div>

        <div class="text-xs text-gray-400 mt-3">
          生成时间：{{ r.generated_at?.slice(0,16)?.replace('T', ' ') }}
        </div>
      </div>
    </div>
    <div v-if="reports.length === 0" class="card p-12 text-center text-gray-400 text-sm">暂无报告，点击上方按钮生成</div>
  </div>
</template>
