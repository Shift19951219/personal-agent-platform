# Personal Agent Platform

个人工作学习管理系统 — AI Agent 驱动的 Notion 风格工具

## 功能模块
- 工作管理：任务创建/跟踪/统计
- 学习管理：学习计划/笔记/进度
- 知识库：文档上传/URL 抓取/AI 搜索
- 报告中心：周报/月报/年报自动生成
- Agent 对话：自然语言操控系统

## 技术栈
- 后端：Python FastAPI + SQLAlchemy + SQLite
- 前端：Vue 3 + Vite + TypeScript + Tailwind CSS
- 部署：Docker Compose

## 部署

1. 配置 LLM API Key（编辑 .env 或 docker-compose.yml）
2. `docker compose up -d`
3. 访问 http://192.168.84.10

## API 文档
http://192.168.84.10/docs
