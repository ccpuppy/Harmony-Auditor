# AI 个人知识库 + 职场提效助手 - 项目规格说明

## 1. 项目概述

**项目名称**: AI Workplace Assistant (AI职场助手)
**项目类型**: 全栈 Web 应用
**核心功能**: 整合个人知识库管理、任务管理、数据分析与 AI 助手功能的职场提效工具
**目标用户**: 职场人士、自由职业者、学生

## 2. 技术栈

### 前端
- React 18 + JavaScript
- React Router v6 (路由管理)
- Axios (HTTP 请求)
- Chart.js + react-chartjs-2 (数据可视化)
- 日期处理: dayjs

### 后端
- Node.js + Express
- SQLite (数据库，使用 better-sqlite3)
- Hugging Face Transformers (AI 问答)

### AI 支持
- 模型: distilbert-base-uncased-distilled-squad (问答模型)
- 规则引擎 (任务推荐)

## 3. 功能模块

### 3.1 知识库管理
- **添加知识条目**: 标题、内容、标签
- **删除知识条目**: 支持批量删除
- **更新知识条目**: 编辑标题、内容、标签
- **标签分类**: 支持多标签、标签筛选
- **搜索功能**: 关键字全文搜索

### 3.2 任务管理
- **创建任务**: 标题、描述、优先级(高/中/低)、截止日期
- **编辑任务**: 修改所有字段
- **删除任务**: 支持删除
- **状态跟踪**: 待办/进行中/已完成
- **自动提醒**: 临近截止日期提醒

### 3.3 数据分析与报告
- **工作效率报告**: 完成任务数、时间花费统计
- **可视化图表**:
  - 任务完成率饼图
  - 每周任务趋势折线图
  - 优先级分布柱状图
  - 知识库分类统计饼图

### 3.4 AI 助手
- **问答系统**: 基于知识库内容回答问题
- **智能建议**: 提供工作效率提升建议
- **任务推荐**: 根据知识库内容推荐相关任务

## 4. 数据模型

### Knowledge (知识条目)
```json
{
  "id": "integer (primary key)",
  "title": "string (required)",
  "content": "text (required)",
  "tags": "string (comma-separated)",
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

### Task (任务)
```json
{
  "id": "integer (primary key)",
  "title": "string (required)",
  "description": "text",
  "priority": "string (high/medium/low)",
  "status": "string (todo/in_progress/done)",
  "due_date": "date",
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

## 5. API 接口

### 知识库
- `GET /api/knowledge` - 获取所有知识条目 (支持 ?search= 和 ?tag= 参数)
- `POST /api/knowledge` - 创建知识条目
- `PUT /api/knowledge/:id` - 更新知识条目
- `DELETE /api/knowledge/:id` - 删除知识条目
- `GET /api/knowledge/tags` - 获取所有标签

### 任务
- `GET /api/tasks` - 获取所有任务 (支持筛选参数)
- `POST /api/tasks` - 创建任务
- `PUT /api/tasks/:id` - 更新任务
- `DELETE /api/tasks/:id` - 删除任务
- `PATCH /api/tasks/:id/status` - 更新任务状态

### 数据分析
- `GET /api/analytics/overview` - 获取概览数据
- `GET /api/analytics/task-stats` - 获取任务统计数据
- `GET /api/analytics/knowledge-stats` - 获取知识库统计数据

### AI 助手
- `POST /api/ai/ask` - 问答接口
- `GET /api/ai/suggestions` - 获取效率建议

## 6. 项目结构

```
d:\2\1/
├── backend/
│   ├── server.js
│   ├── database.js
│   ├── routes/
│   │   ├── knowledge.js
│   │   ├── tasks.js
│   │   ├── analytics.js
│   │   └── ai.js
│   ├── models/
│   │   └── init.js
│   └── package.json
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Layout.jsx
│   │   │   ├── Sidebar.jsx
│   │   │   ├── KnowledgeBase/
│   │   │   ├── TaskManager/
│   │   │   ├── Analytics/
│   │   │   └── AIAssistant/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   └── main.jsx
│   ├── package.json
│   └── vite.config.js
└── SPEC.md
```

## 7. 验收标准

1. 知识库支持添加、编辑、删除、搜索功能
2. 任务管理支持 CRUD 操作、状态切换、优先级设置
3. 数据分析展示至少 3 种图表
4. AI 问答基于知识库内容回答问题
5. 应用可通过 npm 脚本启动
6. 无明显前端错误和控制台错误
