<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { tasksApi, learningsApi, reportsApi } from '../api'

const taskStats = ref({ total: 0, done: 0, doing: 0, todo: 0 })
const learningStats = ref({ total: 0, done: 0, total_minutes: 0 })
const recentReports = ref<any[]>([])

const hour = new Date().getHours()
const greeting = hour < 6 ? '夜深了' : hour < 9 ? '早上好' : hour < 12 ? '上午好' : hour < 14 ? '中午好' : hour < 18 ? '下午好' : '晚上好'
const today = new Date().toLocaleDateString('zh-CN', { year: 'numeric', month: 'long', day: 'numeric', weekday: 'long' })

onMounted(async () => {
  try { const { data: t } = await tasksApi.stats(); taskStats.value = t } catch {}
  try { const { data: l } = await learningsApi.stats(); learningStats.value = l } catch {}
  try { const { data: r } = await reportsApi.list(); recentReports.value = r.slice(0, 3) } catch {}
})

const completionRate = computed(() => taskStats.value.total ? Math.round(taskStats.value.done / taskStats.value.total * 100) : 0)
</script>

<template>
  <div class="max-w-6xl mx-auto min-h-full pb-8">
    <div class="mb-8">
      <h1 class="text-2xl font-semibold text-gray-800 tracking-tight">{{ greeting }}</h1>
      <p class="text-gray-500 text-sm mt-1.5">{{ today }}</p>
    </div>

    <div class="grid grid-cols-1 md:grid-cols-3 gap-5 mb-10">
      <div class="stat-card">
        <div class="flex items-center justify-between mb-3">
          <span class="stat-label">工作任务</span>
          <span class="text-2xl">📋</span>
        </div>
        <div class="flex items-baseline gap-2">
          <span class="stat-value">{{ taskStats.done }}</span>
          <span class="stat-suffix">/ {{ taskStats.total }}</span>
        </div>
        <div class="mt-3 space-y-1">
          <div class="h-2 bg-warm-100 rounded-full overflow-hidden">
            <div class="h-full bg-amber-400 rounded-full transition-all duration-500" :style="{ width: completionRate + '%' }" />
          </div>
          <div class="flex justify-between text-xs text-gray-500">
            <span>{{ completionRate }}% 完成</span>
            <span>{{ taskStats.doing }} 进行中 · {{ taskStats.todo }} 待办</span>
          </div>
        </div>
      </div>

      <div class="stat-card">
        <div class="flex items-center justify-between mb-3">
          <span class="stat-label">学习进度</span>
          <span class="text-2xl">📖</span>
        </div>
        <div class="flex items-baseline gap-2">
          <span class="stat-value">{{ learningStats.done }}</span>
          <span class="stat-suffix">/ {{ learningStats.total }}</span>
        </div>
        <div class="mt-3 text-xs text-gray-500 space-y-1">
          <div class="flex items-center gap-2">
            <span class="w-2 h-2 rounded-full bg-blue-400" />
            累计学习 {{ Math.round(learningStats.total_minutes / 60 * 10) / 10 }} 小时
          </div>
          <div class="flex items-center gap-2">
            <span class="w-2 h-2 rounded-full bg-amber-400" />
            {{ learningStats.total - learningStats.done }} 项进行中
          </div>
        </div>
      </div>

      <div class="stat-card">
        <div class="flex items-center justify-between mb-3">
          <span class="stat-label">最近报告</span>
          <span class="text-2xl">📊</span>
        </div>
        <div v-if="recentReports.length" class="space-y-2">
          <div v-for="r in recentReports" :key="r.id"
            class="flex items-center gap-2 py-1.5 px-2.5 bg-warm-50 rounded-lg text-sm text-gray-700">
            <span class="text-base">{{ r.type === 'weekly' ? '🗓' : r.type === 'monthly' ? '📆' : '📊' }}</span>
            <span class="text-xs text-gray-500">{{ r.period_start?.slice(0,10) }} ~ {{ r.period_end?.slice(0,10) }}</span>
          </div>
        </div>
        <div v-else class="flex flex-col items-center py-4 text-gray-400">
          <p class="text-sm">暂无报告</p>
          <p class="text-xs mt-0.5">去报告中心生成一份</p>
        </div>
      </div>
    </div>

    <h2 class="text-base font-medium text-gray-700 mb-4">功能模块</h2>
    <div class="grid grid-cols-1 md:grid-cols-2 gap-5">
      <router-link to="/tasks" class="card-hover p-5 flex items-start gap-4">
        <div class="w-12 h-12 bg-amber-50 rounded-xl flex items-center justify-center shrink-0">
          <svg class="w-6 h-6 text-amber-600" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-6 9l2 2 4-4" /></svg>
        </div>
        <div class="flex-1 min-w-0">
          <div class="flex items-center justify-between">
            <h3 class="font-medium text-gray-800">工作管理</h3>
            <span class="text-xs text-amber-600 opacity-0 group-hover:opacity-100 transition-opacity">进入 →</span>
          </div>
          <p class="text-sm text-gray-500 mt-1">管理任务、跟踪进度、记录工时</p>
        </div>
      </router-link>

      <router-link to="/learnings" class="card-hover p-5 flex items-start gap-4">
        <div class="w-12 h-12 bg-blue-50 rounded-xl flex items-center justify-center shrink-0">
          <svg class="w-6 h-6 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" /></svg>
        </div>
        <div class="flex-1 min-w-0">
          <div class="flex items-center justify-between">
            <h3 class="font-medium text-gray-800">学习管理</h3>
            <span class="text-xs text-amber-600 opacity-0 group-hover:opacity-100 transition-opacity">进入 →</span>
          </div>
          <p class="text-sm text-gray-500 mt-1">学习计划、笔记记录、进度追踪</p>
        </div>
      </router-link>

      <router-link to="/knowledge" class="card-hover p-5 flex items-start gap-4">
        <div class="w-12 h-12 bg-purple-50 rounded-xl flex items-center justify-center shrink-0">
          <svg class="w-6 h-6 text-purple-600" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 8h14M5 8a2 2 0 110-4h14a2 2 0 110 4M5 8v10a2 2 0 002 2h10a2 2 0 002-2V8m-9 4h4" /></svg>
        </div>
        <div class="flex-1 min-w-0">
          <div class="flex items-center justify-between">
            <h3 class="font-medium text-gray-800">知识库</h3>
            <span class="text-xs text-amber-600 opacity-0 group-hover:opacity-100 transition-opacity">进入 →</span>
          </div>
          <p class="text-sm text-gray-500 mt-1">文档上传、URL 抓取、智能搜索与总结</p>
        </div>
      </router-link>

      <router-link to="/reports" class="card-hover p-5 flex items-start gap-4">
        <div class="w-12 h-12 bg-green-50 rounded-xl flex items-center justify-center shrink-0">
          <svg class="w-6 h-6 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 17v-2m3 2v-4m3 4v-6m2 10H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" /></svg>
        </div>
        <div class="flex-1 min-w-0">
          <div class="flex items-center justify-between">
            <h3 class="font-medium text-gray-800">报告中心</h3>
            <span class="text-xs text-amber-600 opacity-0 group-hover:opacity-100 transition-opacity">进入 →</span>
          </div>
          <p class="text-sm text-gray-500 mt-1">自动生成周报、月报、年报</p>
        </div>
      </router-link>

      <router-link to="/goals" class="card-hover p-5 flex items-start gap-4">
        <div class="w-12 h-12 bg-rose-50 rounded-xl flex items-center justify-center shrink-0">
          <svg class="w-6 h-6 text-rose-600" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z" /></svg>
        </div>
        <div class="flex-1 min-w-0">
          <div class="flex items-center justify-between">
            <h3 class="font-medium text-gray-800">目标管理</h3>
            <span class="text-xs text-amber-600 opacity-0 group-hover:opacity-100 transition-opacity">进入 →</span>
          </div>
          <p class="text-sm text-gray-500 mt-1">设定工作学习目标，跟踪达成情况</p>
        </div>
      </router-link>
    </div>
  </div>
</template>
