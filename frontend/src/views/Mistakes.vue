<template>
  <div class="mistakes-page">
    <h2 class="page-title">错词本</h2>

    <!-- 错词统计概览 -->
    <el-row :gutter="16" class="stats-row">
      <el-col :span="6">
        <el-statistic title="错词总数" :value="totalMistakes" />
      </el-col>
      <el-col :span="6">
        <el-statistic title="高错误率 (>3次)" :value="highErrorCount" />
      </el-col>
      <el-col :span="6">
        <el-statistic title="掌握度" :value="masteryStats.average_score">
          <template #suffix><span style="font-size:14px">%</span></template>
        </el-statistic>
      </el-col>
      <el-col :span="6">
        <el-statistic title="今日已练习" :value="overview.today_attempts" />
      </el-col>
    </el-row>

    <!-- 错词表格 -->
    <el-card class="table-card">
      <template #header>
        <div class="card-header">
          <span>错词列表</span>
          <div class="header-actions">
            <el-input
              v-model="searchKeyword"
              placeholder="搜索单词..."
              clearable
              style="width: 200px"
            >
              <template #prefix><el-icon><Search /></el-icon></template>
            </el-input>
          </div>
        </div>
      </template>

      <el-table
        :data="filteredMistakes"
        stripe
        v-loading="isLoading"
        empty-text="暂无错词，继续保持！"
      >
        <el-table-column type="index" label="#" width="50" />
        <el-table-column prop="word_text" label="单词" width="160" sortable="custom" />
        <el-table-column prop="meaning" label="释义" width="140" />
        <el-table-column label="错误次数" width="110" sortable="custom" align="center">
          <template #default="{ row }">
            <el-badge :value="row.wrong_count" :type="row.wrong_count > 3 ? 'danger' : 'warning'" />
          </template>
        </el-table-column>
        <el-table-column prop="last_wrong" label="最近错误" width="170" sortable="custom" />
        <el-table-column label="操作" width="120" align="center">
          <template #default="{ row }">
            <el-button text type="primary" size="small" @click="goPractice(row)">练习</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-wrap">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.size"
          :total="totalMistakes"
          layout="total, prev, pager, next"
          background
          small
        />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getStatsOverview, getStatsTrend, getMasteryList } from '@/api'
import { getMistakes as apiGetMistakes } from '@/api'

const router = useRouter()

const mistakeList = ref([])
const masteryStats = ref({ average_score: 0, total_mastered_words: 0 })
const overview = ref({ today_attempts: 0 })
const searchKeyword = ref('')
const isLoading = ref(false)
const pagination = ref({ page: 1, size: 10 })

const totalMistakes = computed(() => mistakeList.value.length)
const highErrorCount = computed(() =>
  mistakeList.value.filter((m) => m.wrong_count > 3).length
)

const filteredMistakes = computed(() => {
  if (!searchKeyword.value) return mistakeList.value
  const kw = searchKeyword.value.toLowerCase()
  return mistakeList.value.filter(
    (m) => m.word_text.toLowerCase().includes(kw)
      || (m.meaning && m.meaning.includes(kw))
  )
})

function goPractice(row) {
  router.push('/practice')
}

async function loadData() {
  isLoading.value = true
  try {
    const [mistakesRes, masteryRes, overviewRes] = await Promise.all([
      apiGetMistakes(),
      getMasteryList(),
      getStatsOverview(),
    ])
    mistakeList.value = mistakesRes.data.mistakes || []
    masteryStats.value = masteryRes.data
    overview.value = overviewRes.data
  } catch (e) {
    console.error('加载错词本失败:', e)
  } finally {
    isLoading.value = false
  }
}

onMounted(loadData)
</script>

<style scoped>
.mistakes-page {
  max-width: 1000px;
  margin: 0 auto;
}
.page-title {
  margin-bottom: 20px;
  font-size: 22px;
  color: #303133;
}
.stats-row {
  margin-bottom: 20px;
}
.table-card {
  margin-bottom: 20px;
}
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.header-actions {
  display: flex;
  gap: 10px;
  align-items: center;
}
.pagination-wrap {
  display: flex;
  justify-content: flex-end;
  margin-top: 16px;
}
</style>
