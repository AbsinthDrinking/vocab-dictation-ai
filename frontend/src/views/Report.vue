<template>
  <div class="report-page">
    <h2 class="page-title">学习报告</h2>

    <div class="report-toolbar">
      <el-radio-group v-model="reportRange" @change="loadData">
        <el-radio-button value="7">近 7 天</el-radio-button>
        <el-radio-button value="30">近 30 天</el-radio-button>
        <el-radio-button value="90">近 90 天</el-radio-button>
      </el-radio-group>
      <el-button type="primary" @click="generateAIReport" :loading="generating">
        <el-icon><MagicStick /></el-icon>
        AI 生成报告
      </el-button>
    </div>

    <!-- 数据概览 -->
    <el-row :gutter="16" class="overview-row">
      <el-col :span="6">
        <el-card shadow="hover" class="metric-card">
          <div class="metric-icon" style="background:#ecf5ff"><el-icon :size="28" color="#409eff"><Edit /></el-icon></div>
          <div class="metric-info">
            <div class="metric-value">{{ overview.total_attempts }}</div>
            <div class="metric-label">总练习次数</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="metric-card">
          <div class="metric-icon" style="background:#f0f9eb"><el-icon :size="28" color="#67c23a"><CircleCheck /></el-icon></div>
          <div class="metric-info">
            <div class="metric-value">{{ overview.accuracy }}%</div>
            <div class="metric-label">正确率</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="metric-card">
          <div class="metric-icon" style="background:#fef0f0"><el-icon :size="28" color="#f56c6c"><Warning /></el-icon></div>
          <div class="metric-info">
            <div class="metric-value">{{ overview.mistake_count }}</div>
            <div class="metric-label">错词数量</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="metric-card">
          <div class="metric-icon" style="background:#fdf6ec"><el-icon :size="28" color="#e6a23c"><Timer /></el-icon></div>
          <div class="metric-info">
            <div class="metric-value">{{ overview.mastered_count }}</div>
            <div class="metric-label">已掌握词</div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 正确率趋势 + 薄弱环节 -->
    <el-row :gutter="16">
      <el-col :span="14">
        <el-card class="chart-card">
          <template #header><span>正确率趋势</span></template>
          <div class="chart-area">
            <div class="bar-chart">
              <div v-for="item in trendData" :key="item.date" class="bar-item">
                <div class="bar-fill" :style="{ height: item.total > 0 ? (item.correct / item.total * 100) + '%' : '0%' }"></div>
                <span class="bar-label">{{ item.date.slice(5) }}</span>
              </div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="10">
        <el-card class="weakness-card">
          <template #header><span>薄弱环节</span></template>
          <div class="weakness-list" v-if="weakAreas.length > 0">
            <div v-for="area in weakAreas" :key="area.category" class="weakness-item">
              <div class="weakness-header">
                <span class="weakness-category">{{ area.category }}</span>
                <span :class="['weakness-accuracy', area.accuracy >= 80 ? 'good' : area.accuracy >= 60 ? 'medium' : 'poor']">
                  {{ area.accuracy }}%
                </span>
              </div>
              <el-progress :percentage="area.accuracy" :color="area.accuracy >= 80 ? '#67c23a' : area.accuracy >= 60 ? '#e6a23c' : '#f56c6c'" :stroke-width="8" />
            </div>
          </div>
          <el-empty v-else description="暂无数据" :image-size="60" />
        </el-card>
      </el-col>
    </el-row>

    <!-- AI 学习报告 -->
    <el-card class="ai-report-card" v-if="aiReport">
      <template #header>
        <div class="card-header">
          <span>AI 学习分析</span>
          <el-tag type="success">由 AI 生成</el-tag>
        </div>
      </template>
      <div class="ai-report-content">
        <div class="ai-section">
          <h4>综合评估</h4>
          <p>{{ aiReport.summary }}</p>
        </div>
        <div class="ai-section" v-if="aiReport.strengths.length">
          <h4>你的强项</h4>
          <el-tag v-for="s in aiReport.strengths" :key="s" type="success" effect="plain" class="strength-tag">{{ s }}</el-tag>
        </div>
        <div class="ai-section" v-if="aiReport.suggestions.length">
          <h4>改进建议</h4>
          <ul class="suggestion-list">
            <li v-for="(sug, idx) in aiReport.suggestions" :key="idx">{{ sug }}</li>
          </ul>
        </div>
      </div>
    </el-card>

    <el-empty v-if="!aiReport && !generating" description="点击「AI 生成报告」获取智能学习分析" />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import {
  getStatsOverview, getStatsTrend, getWeakAreas,
  getPersonalizedAdvice, getStreak,
} from '@/api'

const reportRange = ref('7')
const generating = ref(false)

const overview = ref({ total_attempts: 0, accuracy: 0, mistake_count: 0, mastered_count: 0 })
const trendData = ref([])
const weakAreas = ref([])
const aiReport = ref(null)

async function loadData() {
  try {
    const [ov, tr, wa] = await Promise.all([
      getStatsOverview(),
      getStatsTrend(Number(reportRange.value)),
      getWeakAreas(),
    ])
    overview.value = ov.data
    trendData.value = tr.data.data || []
    weakAreas.value = wa.data.weak_areas || []
  } catch (e) {
    console.error('加载报告数据失败:', e)
  }
}

async function generateAIReport() {
  generating.value = true
  try {
    const [advice, streak] = await Promise.all([
      getPersonalizedAdvice(),
      getStreak(),
    ])
    aiReport.value = {
      summary: [
        `在近 ${reportRange.value} 天内，你共完成 ${overview.value.total_attempts} 次练习，正确率 ${overview.value.accuracy}%。`,
        `当前有 ${overview.value.mistake_count} 个错词待复习，连续打卡 ${streak.data.streak} 天。`,
        advice.data.advice,
      ].join('\n'),
      strengths: [],
      suggestions: advice.data.recommendations || [],
    }
    ElMessage.success('报告已生成')
  } catch (e) {
    ElMessage.error('生成报告失败')
    console.error(e)
  } finally {
    generating.value = false
  }
}

onMounted(loadData)
</script>

<style scoped>
.report-page { max-width: 1100px; margin: 0 auto; }
.page-title { margin-bottom: 20px; font-size: 22px; color: #303133; }
.report-toolbar { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
.overview-row { margin-bottom: 20px; }
.metric-card :deep(.el-card__body) { display: flex; align-items: center; gap: 14px; width: 100%; }
.metric-icon { width: 52px; height: 52px; border-radius: 12px; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
.metric-value { font-size: 24px; font-weight: 700; color: #303133; }
.metric-label { font-size: 13px; color: #909399; }
.chart-card { margin-bottom: 20px; }
.chart-area { height: 200px; display: flex; align-items: flex-end; }
.bar-chart { display: flex; align-items: flex-end; gap: 8px; height: 180px; width: 100%; padding: 0 10px; }
.bar-item { flex: 1; display: flex; flex-direction: column; align-items: center; height: 100%; justify-content: flex-end; }
.bar-fill { width: 100%; max-width: 40px; background: linear-gradient(180deg, #409eff, #79bbff); border-radius: 4px 4px 0 0; min-height: 2px; }
.bar-label { margin-top: 6px; font-size: 11px; color: #909399; }
.weakness-card { margin-bottom: 20px; }
.weakness-list { display: flex; flex-direction: column; gap: 14px; }
.weakness-header { display: flex; justify-content: space-between; margin-bottom: 4px; }
.weakness-category { font-weight: 500; }
.weakness-accuracy { font-weight: 600; }
.weakness-accuracy.good { color: #67c23a; } .weakness-accuracy.medium { color: #e6a23c; } .weakness-accuracy.poor { color: #f56c6c; }
.ai-report-card { margin-bottom: 20px; }
.ai-report-content { line-height: 1.8; }
.ai-section { margin-bottom: 20px; }
.ai-section h4 { margin-bottom: 8px; }
.strength-tag { margin-right: 6px; margin-bottom: 4px; }
.suggestion-list { padding-left: 20px; }
.suggestion-list li { margin-bottom: 4px; color: #606266; }
</style>
