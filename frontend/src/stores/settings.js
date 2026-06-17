import { defineStore } from 'pinia'
import { ref, watch } from 'vue'

export const useSettingsStore = defineStore('settings', () => {
  // ===== 状态 =====
  const dailyGoal = ref(20)
  const practiceMode = ref('en2zh')     // 'en2zh' | 'zh2en' | 'mixed'
  const autoPlayAudio = ref(true)
  const showPhonetic = ref(true)
  const reviewInterval = ref(1)         // 复习间隔 (天)
  const apiProvider = ref('claude')     // 'claude' | 'openai'
  const apiKey = ref('')

  // ===== 初始化：从 localStorage 读取 =====
  function loadFromStorage() {
    try {
      const saved = localStorage.getItem('vocab-settings')
      if (saved) {
        const data = JSON.parse(saved)
        dailyGoal.value = data.dailyGoal ?? 20
        practiceMode.value = data.practiceMode ?? 'en2zh'
        autoPlayAudio.value = data.autoPlayAudio ?? true
        showPhonetic.value = data.showPhonetic ?? true
        reviewInterval.value = data.reviewInterval ?? 1
        apiProvider.value = data.apiProvider ?? 'claude'
        apiKey.value = data.apiKey ?? ''
      }
    } catch (e) {
      console.error('加载设置失败:', e)
    }
  }

  // ===== 持久化到 localStorage =====
  function saveToStorage() {
    localStorage.setItem(
      'vocab-settings',
      JSON.stringify({
        dailyGoal: dailyGoal.value,
        practiceMode: practiceMode.value,
        autoPlayAudio: autoPlayAudio.value,
        showPhonetic: showPhonetic.value,
        reviewInterval: reviewInterval.value,
        apiProvider: apiProvider.value,
        apiKey: apiKey.value,
      })
    )
  }

  // 监听变化自动保存
  watch(
    [dailyGoal, practiceMode, autoPlayAudio, showPhonetic, reviewInterval, apiProvider, apiKey],
    () => saveToStorage(),
    { deep: true }
  )

  return {
    dailyGoal,
    practiceMode,
    autoPlayAudio,
    showPhonetic,
    reviewInterval,
    apiProvider,
    apiKey,
    loadFromStorage,
  }
})
