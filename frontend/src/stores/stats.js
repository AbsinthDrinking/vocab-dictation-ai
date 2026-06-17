import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { getStatsOverview, getStatsTrend, getWordStats } from '@/api'

export const useStatsStore = defineStore('stats', () => {
  // ===== 状态 =====
  const overview = ref({
    total_attempts: 0,
    correct_count: 0,
    accuracy: 0,
    today_attempts: 0,
    today_correct: 0,
  })
  const trendData = ref([])
  const isLoading = ref(false)

  // ===== 计算属性 =====
  const todayAccuracy = computed(() =>
    overview.value.today_attempts > 0
      ? Math.round((overview.value.today_correct / overview.value.today_attempts) * 100)
      : 0
  )

  // ===== 方法 =====

  /** 加载统计概览 */
  async function fetchOverview() {
    isLoading.value = true
    try {
      const res = await getStatsOverview()
      overview.value = res.data
    } catch (e) {
      console.error('获取统计概览失败:', e)
    } finally {
      isLoading.value = false
    }
  }

  /** 加载趋势数据 */
  async function fetchTrend(days = 7) {
    try {
      const res = await getStatsTrend(days)
      trendData.value = res.data.data
    } catch (e) {
      console.error('获取趋势数据失败:', e)
    }
  }

  /** 获取指定单词统计 */
  async function fetchWordStats(wordId) {
    try {
      const res = await getWordStats(wordId)
      return res.data
    } catch (e) {
      console.error('获取单词统计失败:', e)
      return null
    }
  }

  return {
    overview,
    trendData,
    isLoading,
    todayAccuracy,
    fetchOverview,
    fetchTrend,
    fetchWordStats,
  }
})
