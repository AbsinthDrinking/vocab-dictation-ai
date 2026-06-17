import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { getNextWord, submitAnswer } from '@/api'

export const usePracticeStore = defineStore('practice', () => {
  // ===== 状态 =====
  const currentWord = ref(null)
  const userInput = ref('')
  const lastResult = ref(null)        // { correct, correctAnswer, message }
  const answerHistory = ref([])       // 本次练习记录
  const isLoading = ref(false)
  const practiceMode = ref('en2zh')  // 'en2zh' | 'zh2en'

  // ===== 计算属性 =====
  const sessionCount = computed(() => answerHistory.value.length)
  const sessionCorrect = computed(() =>
    answerHistory.value.filter((r) => r.correct).length
  )
  const sessionAccuracy = computed(() =>
    sessionCount.value > 0
      ? Math.round((sessionCorrect.value / sessionCount.value) * 100)
      : 0
  )

  // ===== 方法 =====

  /** 获取下一个单词 */
  async function fetchNextWord() {
    isLoading.value = true
    try {
      const res = await getNextWord()
      currentWord.value = res.data
      userInput.value = ''
      lastResult.value = null
    } catch (e) {
      console.error('获取单词失败:', e)
    } finally {
      isLoading.value = false
    }
  }

  /** 提交答案 */
  async function submitCurrentAnswer() {
    if (!currentWord.value || !userInput.value.trim()) return

    try {
      const res = await submitAnswer(
        currentWord.value.word_text,
        userInput.value.trim(),
        practiceMode.value,
      )
      lastResult.value = res.data
      answerHistory.value.push({
        word: currentWord.value.word_text,
        userAnswer: userInput.value.trim(),
        correct: res.data.correct,
        correctAnswer: res.data.correct_answer,
      })
      return res.data
    } catch (e) {
      console.error('提交答案失败:', e)
    }
  }

  /** 切换练习模式 */
  function toggleMode() {
    practiceMode.value = practiceMode.value === 'en2zh' ? 'zh2en' : 'en2zh'
  }

  /** 重置本轮练习 */
  function resetSession() {
    currentWord.value = null
    userInput.value = ''
    lastResult.value = null
    answerHistory.value = []
  }

  return {
    currentWord,
    userInput,
    lastResult,
    answerHistory,
    isLoading,
    practiceMode,
    sessionCount,
    sessionCorrect,
    sessionAccuracy,
    fetchNextWord,
    submitCurrentAnswer,
    toggleMode,
    resetSession,
  }
})
