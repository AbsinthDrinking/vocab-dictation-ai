# Core Goals

开发一个 AI 辅助背单词工具。

- 支持英汉互译练习。
- 记录学习数据、错词和掌握度。
- 自动生成复习计划。
- AI 生成学习分析、复习建议和学习报告。
- 采用 Vue3 + FastAPI + SQLite，保持前后端分离和模块化设计。

# Tech Stack
- Frontend: Vue3 + Vite + Element Plus + Pinia + Axios
- Backend: FastAPI + SQLAlchemy + SQLite
- AI: Claude / OpenAI API for analysis & reports

## System Architecture
```
Frontend (Vue3 + Vite + Element Plus)
├── Pages
│   ├── Practice.vue        # 练习页面
│   ├── Mistakes.vue        # 错词本
│   ├── Plan.vue            # 学习计划 / 打卡
│   ├── Report.vue          # 学习报告
│   └── Settings.vue        # 用户 / 词库设置
│
├── State Management
│   └── Pinia Store
│
└── API Layer
    └── Axios (REST API 调用)

Backend (FastAPI)
├── API Layer (api/)
│   ├── /exercises          # 获取练习题
│   ├── /submit             # 提交答案
│   ├── /analytics          # 错词统计 / 掌握度
│   ├── /scheduler          # 学习计划
│   ├── /ai                 # AI分析
│   └── /review             # 学习报告
│
├── Core Layer (core/)
│   ├── VocabularyEngine    # 单词管理
│   ├── ExerciseEngine      # 练习逻辑
│   ├── AnalyticsEngine     # 错词 / 掌握度计算
│   ├── SchedulerEngine     # 复习计划生成
│   ├── AIEngine            # AI分析与建议
│   └── ReviewEngine        # 学习报告生成
│
├── AOP Layer (aspects/)
│   ├── log_aspect          # 日志
│   ├── time_aspect         # 耗时统计
│   ├── error_aspect        # 异常处理
│   └── ai_aspect           # AI调用封装
│
└── Storage Layer (storage/)
    └── SQLite (vocab.db)


Database (SQLite)
├── users
├── words
├── exercises
├── mistakes
├── mastery
├── plans
└── ai_logs
```