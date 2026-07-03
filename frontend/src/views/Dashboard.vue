<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { tasksApi, learningsApi, reportsApi } from '../api'

const taskStats = ref({ total: 0, done: 0, doing: 0, todo: 0 })
const learningStats = ref({ total: 0, done: 0, total_minutes: 0 })
const recentReports = ref<any[]>([])
const today = new Date().toLocaleDateString('zh-CN', { year: 'numeric', month: 'long', day: 'numeric', weekday: 'long' })

onMounted(async () => {
  try { const { data: t } = await tasksApi.stats(); taskStats.value = t } catch {}
  try { const { data: l } = await learningsApi.stats(); learningStats.value = l } catch {}
  try { const { data: r } = await reportsApi.list(); recentReports.value = r.slice(0, 3) } catch {}
})
</script>

<template>
  <div class="max-w-6xl mx-auto">
    <div class="mb-8">
      <h1 class="text-2xl font-semibold text-gray-800 tracking-tight">早上好</h1>
      <p class="text-gray-500 text-sm mt-1">{{ today }}</p>
    </div>

    <div class="grid grid-cols-3 gap-4 mb-8">
      <div class="card p-5">
        <div class="text-sm text-gray-500 mb-1">工作任务</div>
        <div class="flex items-end gap-2">
          <span class="text-3xl font-semibold text-gray-800">{{ taskStats.done }}</span>
          <span class="text-gray-400 text-sm">/ {{ taskStats.total }} 已完成</span>
        </div>
        <div class="mt-3 h-1.5 bg-warm-100 rounded-full overflow-hidden">
          <div class="h-full bg-amber-400 rounded-full transition-all" :style="{ width: taskStats.total ? (taskStats.done/taskStats.total*100) + '%' : '0%' }" />
        </div>
      </div>

      <div class="card p-5">
        <div class="text-sm text-gray-500 mb-1">学习进度</div>
        <div class="flex items-end gap-2">
          <span class="text-3xl font-semibold text-gray-800">{{ learningStats.done }}</span>
          <span class="text-gray-400 text-sm">/ {{ learningStats.total }} 已完成</span>
        </div>
        <div class="mt-3 text-xs text-gray-500">
          累计学习 {{ Math.round(learningStats.total_minutes / 60 * 10) / 10 }} 小时
        </div>
      </div>

      <div class="card p-5">
        <div class="text-sm text-gray-500 mb-1">最近报告</div>
        <div v-if="recentReports.length" class="space-y-1 mt-2">
          <div v-for="r in recentReports" :key="r.id" class="text-sm text-gray-700">
            {{ r.type === 'weekly' ? '🗓' : r.type === 'monthly' ? '📆' : '📊' }}
            {{ r.period_start?.slice(0,10) }} ~ {{ r.period_end?.slice(0,10) }}
          </div>
        </div>
        <p v-else class="text-gray-400 text-sm mt-2">暂无报告，去生成一份吧</p>
      </div>
    </div>

    <div class="grid grid-cols-2 gap-6">
      <router-link to="/tasks" class="card p-5 group cursor-pointer block">
        <div class="flex items-center gap-3 mb-3">
          <div class="w-10 h-10 bg-amber-50 rounded-xl flex items-center justify-center"><svg class="w-5 h-5 text-amber-600" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-6 9l2 2 4-4" /></svg></div>
          <h3 class="font-medium text-gray-800">工作管理</h3>
        </div>
        <p class="text-sm text-gray-500">管理任务、跟踪进度、记录工时</p>
        <span class="text-xs text-amber-600 mt-3 opacity-0 group-hover:opacity-100 transition-opacity">进入 →</span>
      </router-link>

      <router-link to="/learnings" class="card p-5 group cursor-pointer block">
        <div class="flex items-center gap-3 mb-3">
          <div class="w-10 h-10 bg-blue-50 rounded-xl flex items-center justify-center"><svg class="w-5 h-5 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" /></svg></div>
          <h3 class="font-medium text-gray-800">学习管理</h3>
        </div>
        <p class="text-sm text-gray-500">学习计划、笔记记录、进度追踪</p>
        <span class="text-xs text-amber-600 mt-3 opacity-0 group-hover:opacity-100 transition-opacity">进入 →</span>
      </router-link>

      <router-link to="/knowledge" class="card p-5 group cursor-pointer block">
        <div class="flex items-center gap-3 mb-3">
          <div class="w-10 h-10 bg-purple-50 rounded-xl flex items-center justify-center"><svg class="w-5 h-5 text-purple-600" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 8h14M5 8a2 2 0 110-4h14a2 2 0 110 4M5 8v10a2 2 0 002 2h10a2 2 0 002-2V8m-9 4h4" /></svg></div>
          <h3 class="font-medium text-gray-800">知识库</h3>
        </div>
        <p class="text-sm text-gray-500">文档上传、URL 抓取、智能搜索与总结</p>
        <span class="text-xs text-amber-600 mt-3 opacity-0 group-hover:opacity-100 transition-opacity">进入 →</span>
      </router-link>

      <router-link to="/reports" class="card p-5 group cursor-pointer block">
        <div class="flex items-center gap-3 mb-3">
          <div class="w-10 h-10 bg-green-50 rounded-xl flex items-center justify-center"><svg class="w-5 h-5 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 17v-2m3 2v-4m3 4v-6m2 10H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" /></svg></div>
          <h3 class="font-medium text-gray-800">报告中心</h3>
        </div>
        <p class="text-sm text-gray-500">自动生成周报、月报、年报</p>
        <span class="text-xs text-amber-600 mt-3 opacity-0 group-hover:opacity-100 transition-opacity">进入 →</span>
      </router-link>

      <router-link to="/goals" class="card p-5 group cursor-pointer block">
        <div class="flex items-center gap-3 mb-3">
          <div class="w-10 h-10 bg-rose-50 rounded-xl flex items-center justify-center"><svg class="w-5 h-5 text-rose-600" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z" /></svg></div>
          <h3 class="font-medium text-gray-800">目标管理</h3>
        </div>
        <p class="text-sm text-gray-500">设定工作学习目标，跟踪达成情况</p>
        <span class="text-xs text-amber-600 mt-3 opacity-0 group-hover:opacity-100 transition-opacity">进入 →</span>
      </router-link>
    </div>
  </div>
</template>
