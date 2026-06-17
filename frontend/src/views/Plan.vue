<template>
  <div class="plan-page">
    <h2 class="page-title">学习计划</h2>

    <!-- 顶部统计卡片 -->
    <el-row :gutter="16" class="overview-row">
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <el-statistic title="连续打卡" :value="streak">
            <template #suffix>天</template>
          </el-statistic>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <el-statistic title="本周练习" :value="weekTotal">
            <template #suffix>次</template>
          </el-statistic>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <el-statistic title="累计练习" :value="overview.total_attempts">
            <template #suffix>次</template>
          </el-statistic>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <el-statistic title="待复习" :value="dueReviewCount">
            <template #suffix>词</template>
          </el-statistic>
        </el-card>
      </el-col>
    </el-row>

    <!-- 今日计划 + 日历 -->
    <el-row :gutter="16">
      <el-col :span="14">
        <el-card class="today-card">
          <template #header>
            <div class="card-header">
              <span>今日任务</span>
              <el-tag :type="todayDone >= dailyGoal ? 'success' : 'warning'">
                {{ todayDone >= dailyGoal ? '已完成' : `${todayDone}/${dailyGoal}` }}
              </el-tag>
            </div>
          </template>

          <!-- 每日目标进度 -->
          <div class="daily-goal">
            <div class="goal-label">
              每日目标：{{ dailyGoal }} 词
              <span class="goal-progress">{{ todayDone }}/{{ dailyGoal }}</span>
            </div>
            <el-progress
              :percentage="goalPercent"
              :color="goalPercent >= 100 ? '#67c23a' : '#409eff'"
              :stroke-width="14"
            />
          </div>

          <!-- 任务列表 -->
          <div v-if="todayTasks.length > 0" class="task-list">
            <div v-for="task in todayTasks" :key="task.id" class="task-item">
              <span class="task-title">{{ task.title }}</span>
              <el-tag size="small" :type="task.type === 'review' ? 'warning' : 'primary'" class="task-tag">
                {{ task.type === 'review' ? '复习' : '新词' }}
              </el-tag>
              <span class="task-count">{{ task.count }} 词</span>
              <el-button text type="primary" size="small" @click="startTaskReview(task)">
                去练习
              </el-button>
            </div>
          </div>
          <el-empty v-else description="暂无任务，去练习吧" :image-size="80" />
        </el-card>
      </el-col>

      <!-- 打卡日历 -->
      <el-col :span="10">
        <el-card class="calendar-card">
          <template #header>
            <span>打卡日历</span>
          </template>
          <el-calendar v-model="calendarDate">
            <template #date-cell="{ data }">
              <div class="calendar-cell" :class="{ checked: checkedDays.includes(data.day) }">
                <span>{{ data.day.split('-')[2] }}</span>
              </div>
            </template>
          </el-calendar>
        </el-card>
      </el-col>
    </el-row>

    <!-- 复习计划 -->
    <el-card class="plan-card">
      <template #header>
        <div class="card-header">
          <span>复习计划</span>
          <el-button type="primary" size="small" @click="handleGeneratePlan" :loading="generating">
            根据数据生成计划
          </el-button>
        </div>
      </template>

      <el-timeline v-if="planList.length > 0">
        <el-timeline-item
          v-for="item in planList"
          :key="item.date"
          :timestamp="item.date"
          placement="top"
        >
          <el-card shadow="hover" class="plan-item-card">
            <div class="plan-item-header">
              <span class="plan-title">
                {{ item.date === todayStr ? '今日' : item.date }} 复习计划
              </span>
              <el-tag size="small" type="info">{{ item.word_count || item.words?.length || 0 }} 词</el-tag>
            </div>
          </el-card>
        </el-timeline-item>
      </el-timeline>
      <el-empty v-else description="点击「生成计划」根据掌握度自动安排" :image-size="80" />
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  getStatsOverview, getStatsTrend, getStreak,
  getTodayPlan, generatePlan as apiGeneratePlan, getPlanList,
} from '@/api'
import { useSettingsStore } from '@/stores/settings'

const router = useRouter()
const store = useSettingsStore()

const dailyGoal = computed(() => store.dailyGoal)

// ===== 真实数据 =====
const overview = ref({ total_attempts: 0, today_attempts: 0, today_correct: 0 })
const streak = ref(0)
const weekTotal = ref(0)
const todayTasks = ref([])
const planList = ref([])
const checkedDays = ref([])
const generating = ref(false)
const calendarDate = ref(new Date())

const todayDone = computed(() => overview.value.today_attempts || 0)
const todayStr = computed(() => new Date().toISOString().split('T')[0])
const goalPercent = computed(() =>
  Math.min(Math.round((todayDone.value / dailyGoal.value) * 100), 100)
)
const dueReviewCount = computed(() =>
  todayTasks.value.reduce((sum, t) => sum + t.count, 0)
)

// ===== 方法 =====
async function loadData() {
  try {
    const [ov, st, tr] = await Promise.all([
      getStatsOverview(),
      getStreak(),
      getStatsTrend(7),
    ])
    overview.value = ov.data
    streak.value = st.data.streak

    // 本周总练习次数
    const trend = tr.data.data || []
    weekTotal.value = trend.reduce((s, d) => s + (d.total || 0), 0)

    // 打卡日历：有练习记录的日期
    checkedDays.value = trend.filter(d => d.total > 0).map(d => d.date)
  } catch (e) {
    console.error('加载统计数据失败:', e)
  }

  // 今日任务
  try {
    const plan = await getTodayPlan()
    todayTasks.value = plan.data.tasks || []
  } catch (e) {
    console.error('加载今日计划失败:', e)
  }

  // 复习计划列表
  try {
    const plans = await getPlanList()
    planList.value = plans.data.plans || []
  } catch (e) {
    console.error('加载计划列表失败:', e)
  }
}

async function handleGeneratePlan() {
  generating.value = true
  try {
    const res = await apiGeneratePlan()
    ElMessage.success(res.data.message)
    await loadData()
  } catch (e) {
    ElMessage.error('生成失败')
  } finally {
    generating.value = false
  }
}

function startTaskReview(task) {
  // 跳转到练习页面，带上 only_wrong 参数
  router.push('/practice')
}

onMounted(loadData)
</script>

<style scoped>
.plan-page {
  max-width: 1100px;
  margin: 0 auto;
}

.page-title {
  margin-bottom: 20px;
  font-size: 22px;
  color: #303133;
}

.overview-row {
  margin-bottom: 20px;
}

.stat-card {
  text-align: center;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.today-card {
  margin-bottom: 20px;
}

.daily-goal {
  margin-bottom: 20px;
}

.goal-label {
  margin-bottom: 8px;
  font-size: 14px;
  color: #606266;
}

.goal-progress {
  float: right;
  font-weight: 600;
  color: #409eff;
}

.task-list {
  margin-bottom: 10px;
}

.task-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 0;
  border-bottom: 1px solid #f0f0f0;
}

.task-title {
  font-weight: 500;
  flex: 1;
}

.task-count {
  color: #909399;
  font-size: 13px;
}

.calendar-card {
  margin-bottom: 20px;
}

.calendar-cell {
  text-align: center;
  min-height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.calendar-cell.checked {
  background: #e1f3d8;
  border-radius: 50%;
}

.plan-card {
  margin-bottom: 20px;
}

.plan-item-card {
  padding: 4px 0;
}

.plan-item-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.plan-title {
  font-weight: 600;
  font-size: 15px;
}

.plan-detail {
  display: flex;
  gap: 16px;
  font-size: 13px;
  color: #909399;
}
</style>
