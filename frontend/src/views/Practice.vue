<template>
  <div class="practice-page">
    <h2 class="page-title">📝 词汇练习</h2>

    <!-- 模式切换与统计栏 -->
    <el-row :gutter="16" class="practice-toolbar">
      <el-col :span="12">
        <el-radio-group v-model="store.practiceMode" @change="handleModeChange">
          <el-radio-button value="en2zh">英 → 中</el-radio-button>
          <el-radio-button value="zh2en">中 → 英</el-radio-button>
        </el-radio-group>
      </el-col>
      <el-col :span="12" class="session-stats">
        <span class="stat-badge correct">✅ {{ store.sessionCorrect }}</span>
        <span class="stat-badge wrong">❌ {{ store.sessionCount - store.sessionCorrect }}</span>
        <span class="stat-badge accuracy">
          正确率 {{ store.sessionAccuracy }}%
        </span>
      </el-col>
    </el-row>

    <!-- 练习卡片 -->
    <el-card class="practice-card" v-loading="store.isLoading">
      <template v-if="store.currentWord">
        <!-- 提示词 -->
        <div class="prompt-area">
          <div class="prompt-label">
            {{ store.practiceMode === 'en2zh' ? '请翻译以下单词' : '请输入对应的英文单词' }}
          </div>
          <div class="prompt-word">
            {{ store.practiceMode === 'en2zh' ? store.currentWord.word_text : store.currentWord.meaning }}
          </div>
        </div>

        <!-- 输入区 -->
        <div class="input-area">
          <el-input
            v-model="store.userInput"
            :placeholder="store.practiceMode === 'en2zh' ? '输入中文翻译...' : '输入英文单词...'"
            size="large"
            clearable
            @keyup.enter="handleSubmit"
          >
            <template #append>
              <el-button
                type="primary"
                @click="handleSubmit"
                :loading="submitting"
                :disabled="!store.userInput.trim()"
              >
                提交
              </el-button>
            </template>
          </el-input>
        </div>

        <!-- 结果反馈 -->
        <transition name="el-fade-in">
          <div v-if="store.lastResult" class="result-area">
            <el-alert
              :type="store.lastResult.correct ? 'success' : 'error'"
              :title="store.lastResult.correct ? '🎉 回答正确！' : '😞 回答错误'"
              :description="store.lastResult.correct ? '' : `正确答案: ${store.lastResult.correct_answer}`"
              show-icon
              :closable="false"
            />
          </div>
        </transition>

        <!-- 下一词按钮 -->
        <div class="next-action" v-if="store.lastResult">
          <el-button type="success" size="large" @click="nextWord" :loading="store.isLoading">
            下一题
            <el-icon><ArrowRight /></el-icon>
          </el-button>
        </div>
      </template>

      <!-- 初始状态 -->
      <div v-else-if="!store.isLoading" class="start-area">
        <el-empty description="准备开始练习">
          <el-button type="primary" size="large" @click="startPractice">
            开始练习
          </el-button>
        </el-empty>
      </div>
    </el-card>

    <!-- 本轮记录 -->
    <el-card class="history-card" v-if="store.answerHistory.length > 0">
      <template #header>
        <span>本轮记录 ({{ store.sessionCount }} 题)</span>
        <el-button text type="danger" size="small" @click="store.resetSession()" style="float:right">
          清空记录
        </el-button>
      </template>
      <el-table :data="store.answerHistory" stripe size="small" max-height="300">
        <el-table-column prop="word" label="单词" width="160" />
        <el-table-column prop="userAnswer" label="你的答案" width="180" />
        <el-table-column prop="correctAnswer" label="正确答案" width="180" />
        <el-table-column label="结果" width="80" align="center">
          <template #default="{ row }">
            <el-tag :type="row.correct ? 'success' : 'danger'" size="small">
              {{ row.correct ? '✓' : '✗' }}
            </el-tag>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { usePracticeStore } from '@/stores/practice'

const store = usePracticeStore()
const submitting = ref(false)

async function startPractice() {
  await store.fetchNextWord()
}

async function handleSubmit() {
  if (!store.userInput.trim()) return
  submitting.value = true
  try {
    await store.submitCurrentAnswer()
  } finally {
    submitting.value = false
  }
}

async function nextWord() {
  await store.fetchNextWord()
}

function handleModeChange() {
  store.resetSession()
}

onMounted(() => {
  // 可在此预加载一些数据
})
</script>

<style scoped>
.practice-page {
  max-width: 800px;
  margin: 0 auto;
}

.page-title {
  margin-bottom: 20px;
  font-size: 22px;
  color: #303133;
}

.practice-toolbar {
  margin-bottom: 20px;
}

.session-stats {
  display: flex;
  gap: 12px;
  justify-content: flex-end;
  align-items: center;
}

.stat-badge {
  font-size: 14px;
  font-weight: 500;
  padding: 4px 10px;
  border-radius: 6px;
  background: #f0f2f5;
}

.practice-card {
  margin-bottom: 20px;
}

.prompt-area {
  text-align: center;
  padding: 32px 0;
}

.prompt-label {
  font-size: 14px;
  color: #909399;
  margin-bottom: 16px;
}

.prompt-word {
  font-size: 48px;
  font-weight: 700;
  color: #303133;
  line-height: 1.4;
}

.pronunciation {
  font-size: 18px;
  color: #909399;
  margin-top: 8px;
}

.input-area {
  max-width: 500px;
  margin: 0 auto 20px;
}

.result-area {
  max-width: 500px;
  margin: 0 auto 20px;
}

.next-action {
  text-align: center;
  margin-top: 12px;
}

.start-area {
  padding: 40px 0;
}

.history-card {
  max-width: 800px;
}
</style>
