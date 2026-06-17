<template>
  <el-container class="app-container">
    <!-- 顶部导航 -->
    <el-header class="app-header">
      <div class="header-left">
        <el-icon :size="28" color="#409eff"><Reading /></el-icon>
        <h1>词汇听写 AI</h1>
      </div>
      <div class="header-right">
        <el-tag type="info" effect="plain">今日目标: {{ todayGoal }}</el-tag>
      </div>
    </el-header>

    <el-container>
      <!-- 侧边导航 -->
      <el-aside width="220px" class="app-aside">
        <el-menu
          :default-active="activeMenu"
          router
          :default-openeds="['practice']"
          class="side-menu"
        >
          <el-menu-item index="/practice">
            <el-icon><Edit /></el-icon>
            <span>练习</span>
          </el-menu-item>
          <el-menu-item index="/mistakes">
            <el-icon><Warning /></el-icon>
            <span>错词本</span>
          </el-menu-item>
          <el-menu-item index="/plan">
            <el-icon><Calendar /></el-icon>
            <span>学习计划</span>
          </el-menu-item>
          <el-menu-item index="/report">
            <el-icon><DataAnalysis /></el-icon>
            <span>学习报告</span>
          </el-menu-item>
          <el-menu-item index="/settings">
            <el-icon><Setting /></el-icon>
            <span>设置</span>
          </el-menu-item>
        </el-menu>
      </el-aside>

      <!-- 主内容区 -->
      <el-main class="app-main">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()

const activeMenu = computed(() => route.path)

const todayGoal = computed(() => {
  // 默认每日目标，后续可从 store 读取
  return '20 词'
})
</script>

<style scoped>
.app-container {
  height: 100vh;
}

.app-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: #fff;
  border-bottom: 1px solid #e4e7ed;
  padding: 0 24px;
  height: 60px;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 10px;
}

.header-left h1 {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
  color: #303133;
}

.app-aside {
  background: #fff;
  border-right: 1px solid #e4e7ed;
  overflow-y: auto;
}

.side-menu {
  border-right: none;
  height: 100%;
}

.app-main {
  background: #f5f7fa;
  padding: 24px;
  overflow-y: auto;
}
</style>
