import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 15000,
  headers: { 'Content-Type': 'application/json' },
})

// ==================== 练习相关 ====================

/** 获取下一个练习单词 */
export function getNextWord() {
  return api.get('/practice/next-word')
}

/** 提交练习答案 */
export function submitAnswer(wordText, userAnswer, direction = 'en2zh') {
  return api.post('/practice/submit', { word_text: wordText, user_answer: userAnswer, direction })
}

// ==================== 统计相关 ====================

/** 获取统计概览 */
export function getStatsOverview() {
  return api.get('/stats/overview')
}

/** 获取统计趋势 */
export function getStatsTrend(days = 7) {
  return api.get('/stats/trend', { params: { days } })
}

/** 获取连续打卡天数 */
export function getStreak() {
  return api.get('/stats/streak')
}

/** 获取单词统计数据 */
export function getWordStats(wordId) {
  return api.get(`/stats/word-stats/${wordId}`)
}

/** 获取掌握度列表 */
export function getMasteryList() {
  return api.get('/stats/mastery')
}

/** 获取错词列表 */
export function getMistakes() {
  return api.get('/stats/mistakes')
}

// ==================== 计划管理 ====================

/** 获取今日计划 */
export function getTodayPlan() {
  return api.get('/plans/today')
}

/** 生成复习计划 */
export function generatePlan() {
  return api.post('/plans/generate')
}

/** 获取所有计划 */
export function getPlanList() {
  return api.get('/plans/list')
}

// ==================== 单词管理 ====================

/** 获取单词列表 */
export function getWordList(skip = 0, limit = 20) {
  return api.get('/words/list', { params: { skip, limit } })
}

/** 获取单词详情 */
export function getWordDetail(wordId) {
  return api.get(`/words/${wordId}`)
}

/** 导入单词 */
export function importWords(filePath) {
  return api.post('/words/import', null, { params: { file_path: filePath } })
}

// ==================== AI 建议 ====================

/** 获取个性化学习建议 */
export function getPersonalizedAdvice() {
  return api.get('/advice/personalized')
}

/** 获取薄弱环节分析 */
export function getWeakAreas() {
  return api.get('/advice/weak-areas')
}

export default api
