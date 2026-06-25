# Vocab Dictation AI

AI 辅助英语背单词工具 — 支持英汉互译练习、错词管理、复习计划和 AI 学习分析。

## 主要功能

- **英汉互译练习** — 选择题 / 拼写题，支持英译汉和汉译英两种模式
- **错词本** — 自动记录错词，可按时间 / 词库分类回顾
- **学习计划** — 自动生成每日复习计划，支持打卡追踪
- **AI 学习分析** — 基于 Claude / OpenAI等 API生成掌握度分析、复习建议和学习报告
- **词库管理** — 支持导入自定义词库，灵活配置练习范围

## 技术栈

| 层级 | 技术 |
|------|------|
| 前端 | Vue 3 + Vite + Element Plus + Pinia + Axios |
| 后端 | FastAPI + SQLAlchemy + SQLite |
| AI | Claude / OpenAI API |
| 部署 | Docker Compose |

## 系统架构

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
│   ├── /practice           # 获取练习题 / 提交答案
│   ├── /words              # 词库管理
│   ├── /stats              # 错词统计 / 掌握度
│   ├── /plans              # 学习计划
│   └── /advice             # AI 分析与建议
│
├── Models (models/)
│   └── Pydantic Schemas    # 请求 / 响应模型
│
├── Storage Layer (storage/)
│   ├── SQLite (vocab.db)
│   └── Repository 层      # 数据访问封装
│
└── Utils (utils/)
    └── 工具函数

Database (SQLite)
├── users          # 用户信息
├── words          # 单词库
├── exercises      # 练习记录
├── mistakes       # 错词记录
├── mastery        # 掌握度数据
├── plans          # 学习计划
└── ai_logs        # AI 调用日志
```

## 项目结构

```
vocab-dictation-ai/
├── frontend/                # Vue 3 前端
│   ├── src/
│   │   ├── views/           # 页面组件
│   │   ├── stores/          # Pinia 状态管理
│   │   ├── router/          # Vue Router 路由
│   │   ├── api/             # Axios API 封装
│   │   ├── styles/          # 全局样式
│   │   ├── App.vue
│   │   └── main.js
│   ├── package.json
│   └── vite.config.js
├── backend/                 # FastAPI 后端
│   ├── api/                 # API 路由
│   ├── storage/             # 数据库 & Repository
│   ├── models/              # Pydantic 模型
│   ├── utils/               # 工具函数
│   └── app.py               # 应用入口
├── docker-compose.yml       # Docker 部署
└── words/                   # 词库文件
```

## 快速开始

### 环境要求

- Node.js >= 18
- Python >= 3.10
- Docker (可选)

### 本地开发

```bash
# 1. 启动后端
cd backend
pip install fastapi uvicorn sqlalchemy
python app.py
# FastAPI 运行在 http://localhost:8000

# 2. 启动前端
cd frontend
npm install
npm run dev
# Vite 开发服务器运行在 http://localhost:5173
```

### Docker 部署

```bash
docker-compose up -d
# 前端: http://localhost:3000
# 后端: http://localhost:8000
# API 文档: http://localhost:8000/docs
```

## 图片展示
![alt text](ScreenShot_2026-06-18_070309_352.png)
![alt text](5.png) 
![alt text](2.png) 
![alt text](3.png) 
![alt text](4.png)


https://github.com/user-attachments/assets/50b995ba-511c-4fd7-9810-a4e315d0928d


## License

MIT
