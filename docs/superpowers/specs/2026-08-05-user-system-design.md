# v1 用户系统设计文档

- **日期**：2026-08-05
- **项目**：Personal Agent Platform（`D:\projects\personal-agent-platform`）
- **目标**：加入注册/登录 + 用户数据隔离，为后续多用户使用打基础

---

## 1. 背景

平台目前是单用户、无认证，所有数据全局共享。本次 v1 加入用户系统，
让不同用户注册登录后只能看到自己的任务/学习/文档/报告/目标，Agent 对话
也只基于本人数据。

## 2. 认证方案：Cookie 会话认证

选择 Cookie 会话而非 JWT 的原因：
- 平台经 nginx **同源反代**（`/api/` → backend:8080），Cookie 天然同域携带，无需处理跨域
- 无 token 存 localStorage 的 XSS 风险
- 会话存服务端，可**撤销**（登出即删会话）

安全设置：
- Cookie：`HttpOnly`（JS 无法读取，防 XSS 盗取）+ `SameSite=Lax`（防 CSRF）
- 密码：`bcrypt` 加盐哈希，不存明文

## 3. 数据模型变更

新增两张表：

```text
users
  id            string(36) PK   (uuid)
  username      string(50)  UNIQUE, NOT NULL
  password_hash string(200) NOT NULL
  created_at    datetime

sessions
  id         string(36) PK  (uuid)
  user_id    string(36) FK -> users.id
  token      string(64) UNIQUE  (随机值，存 Cookie 的值)
  expires_at datetime
  created_at datetime
```

现有五张表各加一列 `user_id`（FK -> users.id，索引）：
`tasks` / `learnings` / `documents` / `reports` / `goals`

## 4. 后端接口

新增 `/api/auth`：
| 方法 | 路径 | 说明 |
|---|---|---|
| POST | `/api/auth/register` | `{username, password}` → 建用户 + 发会话 Cookie |
| POST | `/api/auth/login` | `{username, password}` → 校验 + 发会话 Cookie |
| POST | `/api/auth/logout` | 删除当前会话，清 Cookie |
| GET  | `/api/auth/me` | 返回当前用户信息（未登录 401） |

通用认证依赖 `require_user`：读 Cookie 中的 session token → 查 `sessions` 表
（校验未过期）→ 查 `users` → 注入当前用户；失败返回 401。

**所有现有接口改造**：
- 列表：`WHERE user_id = <current>`
- 创建：写入 `user_id`
- 更新/删除：先按 `id + user_id` 查，查不到 404（防止越权操作他人数据）
- 统计接口：同样过滤
- Agent `/api/agent/chat`：`build_context` 只取当前用户数据

## 5. 前端变更

- 新增 `/login` 路由：登录 / 注册双 Tab 表单
- Pinia `auth` store：`user` 状态、`login/register/logout` action、`loadMe()`
- axios 拦截器：401 时清状态并跳 `/login`
- 路由守卫：除 `/login` 外均需登录，未登录重定向
- 顶栏显示当前用户名 + 退出按钮

## 6. 数据迁移

现有数据无归属。方案：`init_db` 时检测是否存在 `user_id` 为空的数据，
在**第一个注册用户创建后**，把全库无主数据分配给该用户（认领）。
之后新建数据一律带归属，避免重复认领。

## 7. 安全加固（顺手修复）

- 收紧 CORS：`allow_origins` 由 `*` 改为站点实际 origin（nginx 同源，实际是
  同源请求，此配置可进一步收窄为不跨域）
- API Key 从 `docker-compose.yml` 移入 `.env`（不回传，本地保留）
- `sessions.token` 用 `secrets.token_urlsafe(48)` 生成

## 8. 测试策略（Playwright E2E）

覆盖：
1. 未登录访问 → 重定向登录页
2. 注册新账号 → 自动登录 → 进入主界面
3. 登出 → 回到登录页
4. 登录（错误密码）→ 提示错误
5. 登录（正确）→ 进入主界面
6. 创建一条任务 → 出现在列表
7. **数据隔离**：账号 B 登录后看不到账号 A 创建的任务/文档

测试结构：`tests/e2e/*.spec.ts`（沿用 e2e-testing 技能规范），
本地跑 `npm run build` 后以 `npx playwright test` 执行。

## 9. 交付物

- 后端：models/user.py、models/session.py、routes/auth.py、require_user 依赖、
  五表加 user_id + 路由过滤、配置项
- 前端：Login.vue、auth store、路由守卫、顶栏用户信息、api 封装
- 测试：Playwright E2E 用例
- 部署：更新后的 Dockerfile/compose 无需结构变化，加 env；构建并部署回服务器
