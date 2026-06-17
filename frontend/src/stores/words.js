import { defineStore } from 'pinia'
import { ref } from 'vue'
import { getWordList, getWordDetail, getPersonalizedAdvice, getWeakAreas } from '@/api'

export const useWordsStore = defineStore('words', () => {
  // ===== 状态 =====
  const wordList = ref([])
  const totalWords = ref(0)
  const wrongWords = ref([])
  const weakAreas = ref([])
  const advice = ref(null)
  const isLoading = ref(false)

  // ===== 方法 =====

  /** 加载单词列表 */
  async function fetchWordList(skip = 0, limit = 20) {
    isLoading.value = true
    try {
      const res = await getWordList(skip, limit)
      wordList.value = res.data.words
      totalWords.value = res.data.total
    } catch (e) {
      console.error('获取单词列表失败:', e)
    } finally {
      isLoading.value = false
    }
  }

  /** 加载单个单词详情 */
  async function fetchWordDetail(wordId) {
    try {
      const res = await getWordDetail(wordId)
      return res.data
    } catch (e) {
      console.error('获取单词详情失败:', e)
      return null
    }
  }

  /** 加载个性化建议 */
  async function fetchAdvice() {
    try {
      const res = await getPersonalizedAdvice()
      advice.value = res.data
    } catch (e) {
      console.error('获取建议失败:', e)
    }
  }

  /** 加载薄弱环节 */
  async function fetchWeakAreas() {
    try {
      const res = await getWeakAreas()
      weakAreas.value = res.data.weak_areas
    } catch (e) {
      console.error('获取薄弱环节失败:', e)
    }
  }

  /** 更新错词列表（本地追加） */
  function addWrongWord(word) {
    const existing = wrongWords.value.find((w) => w.word === word.word)
    if (existing) {
      existing.times++
    } else {
      wrongWords.value.push({ ...word, times: 1 })
    }
  }

  return {
    wordList,
    totalWords,
    wrongWords,
    weakAreas,
    advice,
    isLoading,
    fetchWordList,
    fetchWordDetail,
    fetchAdvice,
    fetchWeakAreas,
    addWrongWord,
  }
})
