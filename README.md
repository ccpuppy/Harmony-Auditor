# AI 个人知识库 + 职场提效助手

## 🎉 项目简介

基于Node.js + React + SQLite的AI驱动职场效率工具，整合知识库管理、任务管理、数据分析和AI助手四大核心功能。

## ✨ 核心功能

### 📚 知识库管理
- 知识条目CRUD（创建、读取、更新、删除）
- 标签分类管理
- 全文搜索功能
- 批量操作（删除、导出）
- JSON格式导入/导出

### ✅ 任务管理
- 任务创建与管理
- 优先级设置（高/中/低）
- 截止日期与过期提醒
- 任务状态（待办/进行中/已完成）
- 批量状态切换和删除

### 📊 数据分析
- 任务完成率统计
- 优先级分布图表
- 知识增长趋势
- 个性化数据分析

### 🤖 AI助手（多Agent协作）
4位专业专家协同工作：
- **⏰ 时间管理顾问** - 番茄工作法、日程安排
- **📋 项目管理顾问** - 任务分解、进度跟踪
- **📚 知识管理专家** - 知识整理、信息检索
- **🚀 效率优化专家** - 工作效率、习惯养成

## 🛠️ 技术栈

### 前端
- React 18 + JavaScript
- React Router v6
- Axios (HTTP请求)
- Chart.js + react-chartjs-2
- Vite (构建工具)

### 后端
- Node.js + Express
- SQLite (sql.js纯JavaScript实现)
- RESTful API架构

## 📦 快速开始

### 安装依赖
```bash
# 后端
cd backend
npm install

# 前端
cd ../frontend
npm install
```

### 启动项目
```bash
# 后端 (端口3001)
cd backend
node server.js

# 前端 (端口3000)
cd ../frontend
npm run dev
```

访问 http://localhost:3000 即可开始使用！

## 🗂️ 项目结构

```
d:/2/1/
├── backend/
│   ├── server.js           # Express服务器
│   ├── database.js         # 数据库配置
│   ├── models/init.js      # 数据库模型
│   ├── routes/
│   │   ├── knowledge.js    # 知识库API
│   │   ├── tasks.js        # 任务API
│   │   ├── analytics.js    # 数据分析API
│   │   └── ai.js           # AI助手API
│   └── package.json
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── AIAssistant/
│   │   │   ├── Analytics/
│   │   │   ├── KnowledgeBase/
│   │   │   ├── TaskManager/
│   │   │   └── Layout.jsx
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── App.css
│   ├── index.html
│   └── package.json
└── README.md
```

## 🤝 贡献指南

1. Fork本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启Pull Request

## 📄 许可证

MIT License

## 🙏 致谢

- React社区
- Express.js团队
- SQLite社区