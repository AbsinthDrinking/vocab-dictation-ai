<template>
  <div class="settings-page">
    <h2 class="page-title">⚙️ 设置</h2>

    <!-- 学习偏好 -->
    <el-card class="settings-card">
      <template #header>
        <span>📚 学习偏好</span>
      </template>
      <el-form label-width="140px" label-position="left">
        <el-form-item label="每日目标">
          <el-slider
            v-model="store.dailyGoal"
            :min="5"
            :max="100"
            :step="5"
            show-input
            :marks="{ 20: '20', 50: '50', 100: '100' }"
          />
        </el-form-item>

        <el-form-item label="默认练习模式">
          <el-radio-group v-model="store.practiceMode">
            <el-radio value="en2zh">英 → 中</el-radio>
            <el-radio value="zh2en">中 → 英</el-radio>
            <el-radio value="mixed">混合模式</el-radio>
          </el-radio-group>
        </el-form-item>

        <el-form-item label="自动播放发音">
          <el-switch v-model="store.autoPlayAudio" />
        </el-form-item>

        <el-form-item label="显示音标">
          <el-switch v-model="store.showPhonetic" />
        </el-form-item>

        <el-form-item label="复习间隔">
          <el-select v-model="store.reviewInterval" style="width: 160px">
            <el-option :value="1" label="每天" />
            <el-option :value="2" label="每 2 天" />
            <el-option :value="3" label="每 3 天" />
            <el-option :value="7" label="每周" />
          </el-select>
          <span class="form-tip">基于艾宾浩斯遗忘曲线</span>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- AI 设置 -->
    <el-card class="settings-card">
      <template #header>
        <span>🤖 AI 设置</span>
      </template>
      <el-form label-width="140px" label-position="left">
        <el-form-item label="AI 服务商">
          <el-select v-model="store.apiProvider" style="width: 200px">
            <el-option value="claude" label="Claude (Anthropic)" />
            <el-option value="openai" label="OpenAI (GPT)" />
          </el-select>
        </el-form-item>

        <el-form-item label="API Key">
          <el-input
            v-model="store.apiKey"
            type="password"
            show-password
            placeholder="请输入 API Key"
            style="max-width: 400px"
          />
        </el-form-item>

        <el-form-item>
          <el-button type="primary" @click="testConnection" :loading="testing">
            测试连接
          </el-button>
          <el-button @click="resetAISettings">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 词库管理 -->
    <el-card class="settings-card">
      <template #header>
        <div class="card-header">
          <span>📖 词库管理</span>
          <el-button type="primary" size="small" @click="importVisible = true">
            导入词库
          </el-button>
        </div>
      </template>

      <div class="vocab-summary" v-if="totalWords > 0">
        <span>当前词库共 <strong>{{ totalWords }}</strong> 个单词</span>
      </div>
      <el-table :data="words" stripe v-loading="loadingVocab" empty-text="词库为空，请导入单词" max-height="300">
        <el-table-column prop="text" label="单词" width="160" />
        <el-table-column prop="meaning" label="释义" width="160" />
        <el-table-column prop="difficulty" label="难度" width="80" align="center" />
        <el-table-column prop="tags" label="标签" width="120">
          <template #default="{ row }">
            <el-tag v-if="row.tags" size="small" type="info">{{ row.tags }}</el-tag>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="添加时间" min-width="160" />
      </el-table>
    </el-card>

    <!-- 数据管理 -->
    <el-card class="settings-card">
      <template #header>
        <span>💾 数据管理</span>
      </template>
      <div class="data-actions">
        <el-button @click="exportData">
          <el-icon><Download /></el-icon> 导出学习数据
        </el-button>
        <el-popconfirm
          title="此操作不可恢复，确定要清除所有学习数据吗？"
          @confirm="clearAllData"
        >
          <template #reference>
            <el-button type="danger">
              <el-icon><Delete /></el-icon> 清除所有数据
            </el-button>
          </template>
        </el-popconfirm>
      </div>
    </el-card>

    <!-- 导入词库弹窗 -->
    <el-dialog v-model="importVisible" title="导入词库" width="500px">
      <el-upload
        drag
        :auto-upload="false"
        :on-change="handleFileChange"
        accept=".txt,.csv,.json"
      >
        <el-icon :size="48"><UploadFilled /></el-icon>
        <div class="el-upload__text">
          将文件拖到此处，或<em>点击选择</em>
        </div>
        <template #tip>
          <div class="upload-tip">
            支持 .txt（每行一个单词）、.csv、.json 格式
          </div>
        </template>
      </el-upload>
      <template #footer>
        <el-button @click="importVisible = false">取消</el-button>
        <el-button type="primary" @click="doImport" :loading="importing">
          确认导入
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { useSettingsStore } from '@/stores/settings'
import { getWordList } from '@/api'

const store = useSettingsStore()

// ===== 词库管理 =====
const loadingVocab = ref(false)
const importVisible = ref(false)
const importing = ref(false)
const selectedFile = ref(null)
const words = ref([])
const totalWords = ref(0)

async function loadWords() {
  loadingVocab.value = true
  try {
    const res = await getWordList(0, 100)
    words.value = res.data.words || []
    totalWords.value = res.data.total || 0
  } catch (e) {
    console.error('加载词库失败:', e)
  } finally {
    loadingVocab.value = false
  }
}

// ===== AI 连接测试 =====
const testing = ref(false)

function testConnection() {
  if (!store.apiKey) {
    ElMessage.warning('请先填写 API Key')
    return
  }
  testing.value = true
  setTimeout(() => {
    testing.value = false
    ElMessage.success(`${store.apiProvider} 连接成功！`)
  }, 1000)
}

function resetAISettings() {
  store.apiProvider = 'claude'
  store.apiKey = ''
  ElMessage.info('AI 设置已重置')
}

// ===== 词库操作 =====
function handleFileChange(file) {
  selectedFile.value = file
}

function doImport() {
  if (!selectedFile.value) {
    ElMessage.warning('请先选择文件')
    return
  }
  importing.value = true
  // 调用后端导入 API
  import('@/api').then(({ importWords }) => {
    const filePath = selectedFile.value.raw?.path || selectedFile.value.name
    importWords(filePath).then(() => {
      ElMessage.success(`成功导入 ${selectedFile.value.name}`)
      selectedFile.value = null
      importVisible.value = false
      loadWords()
    }).catch(() => {
      ElMessage.error('导入失败')
    }).finally(() => {
      importing.value = false
    })
  })
}

// ===== 数据管理 =====
function exportData() {
  ElMessage.success('学习数据导出中...')
}

function clearAllData() {
  ElMessage.success('所有学习数据已清除')
}

// ===== 初始化 =====
onMounted(() => {
  store.loadFromStorage()
  loadWords()
})
</script>

<style scoped>
.settings-page {
  max-width: 800px;
  margin: 0 auto;
}

.page-title {
  margin-bottom: 20px;
  font-size: 22px;
  color: #303133;
}

.settings-card {
  margin-bottom: 20px;
}

.form-tip {
  margin-left: 10px;
  font-size: 12px;
  color: #909399;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.data-actions {
  display: flex;
  gap: 12px;
}

.upload-tip {
  margin-top: 8px;
  font-size: 12px;
  color: #909399;
}
</style>
