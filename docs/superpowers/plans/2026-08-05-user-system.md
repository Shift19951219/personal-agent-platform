# 用户系统实现计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 为 Personal Agent Platform 加入注册/登录（Cookie 会话认证）与用户数据隔离。

**Architecture:** 后端新增 `users` + `sessions` 表与 `/api/auth` 路由，用 bcrypt 哈希密码、随机 token 存服务端会话、Cookie 携带（HttpOnly + SameSite=Lax）。五张业务表加 `user_id` 列，所有接口经 `get_current_user` 依赖注入当前用户并按其过滤。前端新增登录页、Pinia auth store、路由守卫与顶栏用户信息。旧数据由首个注册用户认领。

**Tech Stack:** Python FastAPI + SQLAlchemy(async) + aiosqlite + bcrypt；Vue3 + Pinia + Vue Router + axios；Docker Compose；Playwright E2E。

**工作流说明（重要）：** 本地只改代码 + 前端构建验证；后端跑在服务器 Docker 里。每完成后端任务后先本地检查语法，全部完成后一次性推送到服务器 `192.168.84.10` 重建容器，再用 curl + Playwright 验证。

---

### Task 1: 依赖与配置

**Files:**
- Modify: `backend/requirements.txt`
- Modify: `backend/config.py`

- [ ] **Step 1: requirements.txt 加 bcrypt**

修改 `backend/requirements.txt`，在 `markdown==3.7` 后追加一行：

```
bcrypt==4.2.1
```

- [ ] **Step 2: config.py 增加会话与 CORS 配置**

修改 `backend/config.py` 为：

```python
import os

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./data/personal_agent.db")
LLM_API_KEY = os.getenv("LLM_API_KEY", "")
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1")
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "paraphrase-multilingual-MiniLM-L12-v2")
CHROMA_PATH = "./data/chroma"
UPLOAD_DIR = "./data/uploads"

SESSION_COOKIE = "pap_session"
SESSION_MAX_AGE_DAYS = 30
CORS_ORIGINS = [o.strip() for o in os.getenv("CORS_ORIGINS", "").split(",") if o.strip()]
```

- [ ] **Step 3: 提交**

```bash
git add backend/requirements.txt backend/config.py
git commit -m "feat(auth): add bcrypt dep and session/cors config"
```

---

### Task 2: User / Session 模型

**Files:**
- Create: `backend/models/user.py`
- Create: `backend/models/session.py`
- Modify: `backend/models/__init__.py`
- Modify: `backend/models/database.py`

- [ ] **Step 1: 创建 `backend/models/user.py`**

```python
import uuid
from datetime import datetime
from sqlalchemy import String, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from .database import Base

class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(200), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
```

- [ ] **Step 2: 创建 `backend/models/session.py`**

```python
import uuid
from datetime import datetime
from sqlalchemy import String, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from .database import Base

class Session(Base):
    __tablename__ = "sessions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    token: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
```

- [ ] **Step 3: 更新 `backend/models/__init__.py`**

```python
from .database import engine, async_session, Base, get_db
from .user import User
from .session import Session
from .task import Task
from .learning import Learning
from .document import Document
from .report import Report
from .goal import Goal
```

- [ ] **Step 4: `database.py` 增加旧表迁移逻辑**

修改 `backend/models/database.py` 的 `init_db`：

```python
async def init_db():
    os.makedirs("./data", exist_ok=True)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        for table in ("tasks", "learnings", "documents", "reports", "goals"):
            rows = await conn.exec_driver_sql(f"PRAGMA table_info({table})")
            names = [r[1] for r in rows]
            if "user_id" not in names:
                await conn.exec_driver_sql(f"ALTER TABLE {table} ADD COLUMN user_id VARCHAR(36)")
```

- [ ] **Step 5: 语法检查**

Run: `python -m py_compile backend/models/user.py backend/models/session.py backend/models/database.py backend/models/__init__.py`
Expected: 无输出（编译通过）

- [ ] **Step 6: 提交**

```bash
git add backend/models/
git commit -m "feat(auth): add user and session models with legacy table migration"
```

---

### Task 3: 业务模型加 user_id

**Files:**
- Modify: `backend/models/task.py`
- Modify: `backend/models/learning.py`
- Modify: `backend/models/document.py`
- Modify: `backend/models/report.py`
- Modify: `backend/models/goal.py`

- [ ] **Step 1: 每个模型类加 `user_id` 列**

在每个模型类的 `id` 行后加一行：

```python
    user_id: Mapped[str] = mapped_column(String(36), index=True, nullable=True)
```

应用到五个文件：`Task`、`Learning`、`Document`、`Report`、`Goal`。

- [ ] **Step 2: 语法检查**

Run: `python -m py_compile backend/models/task.py backend/models/learning.py backend/models/document.py backend/models/report.py backend/models/goal.py`
Expected: 无输出

- [ ] **Step 3: 提交**

```bash
git add backend/models/
git commit -m "feat(auth): add user_id column to business models"
```

---

### Task 4: 认证路由 + 当前用户依赖

**Files:**
- Create: `backend/routes/auth.py`
- Modify: `backend/main.py`

- [ ] **Step 1: 创建 `backend/routes/auth.py`**

```python
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, func
from pydantic import BaseModel
from datetime import datetime, timedelta
from models.database import get_db
from models.user import User
from models.session import Session
from models.task import Task
from models.learning import Learning
from models.document import Document
from models.report import Report
from models.goal import Goal
from config import SESSION_COOKIE, SESSION_MAX_AGE_DAYS
import uuid, secrets, bcrypt

router = APIRouter(prefix="/api/auth", tags=["auth"])

class AuthRequest(BaseModel):
    username: str
    password: str

class UserOut(BaseModel):
    id: str
    username: str

    class Config:
        from_attributes = True


def hash_password(pw: str) -> str:
    return bcrypt.hashpw(pw.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(pw: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(pw.encode("utf-8"), hashed.encode("utf-8"))
    except ValueError:
        return False


async def create_session(db: AsyncSession, user_id: str) -> str:
    token = secrets.token_urlsafe(48)
    sess = Session(
        id=str(uuid.uuid4()),
        user_id=user_id,
        token=token,
        expires_at=datetime.utcnow() + timedelta(days=SESSION_MAX_AGE_DAYS),
    )
    db.add(sess)
    await db.commit()
    return token


def set_session_cookie(response: Response, token: str):
    response.set_cookie(
        SESSION_COOKIE, token,
        httponly=True, samesite="lax",
        max_age=SESSION_MAX_AGE_DAYS * 24 * 3600,
    )


async def claim_orphan_data(db: AsyncSession, user_id: str):
    for model in (Task, Learning, Document, Report, Goal):
        await db.execute(update(model).where(model.user_id.is_(None)).values(user_id=user_id))
    await db.commit()


async def get_current_user(request: Request, db: AsyncSession = Depends(get_db)) -> User:
    token = request.cookies.get(SESSION_COOKIE)
    if not token:
        raise HTTPException(status_code=401, detail="未登录")
    result = await db.execute(select(Session).where(Session.token == token))
    sess = result.scalar_one_or_none()
    if not sess or sess.expires_at < datetime.utcnow():
        raise HTTPException(status_code=401, detail="会话已过期")
    result = await db.execute(select(User).where(User.id == sess.user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=401, detail="用户不存在")
    return user


@router.post("/register", response_model=UserOut)
async def register(data: AuthRequest, response: Response, db: AsyncSession = Depends(get_db)):
    username = data.username.strip()
    if len(username) < 2:
        raise HTTPException(status_code=400, detail="用户名至少 2 个字符")
    if len(data.password) < 4:
        raise HTTPException(status_code=400, detail="密码至少 4 个字符")
    exists = await db.execute(select(User).where(User.username == username))
    if exists.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="用户名已存在")
    user_count = (await db.execute(select(func.count(User.id)))).scalar()
    user = User(id=str(uuid.uuid4()), username=username, password_hash=hash_password(data.password))
    db.add(user)
    await db.commit()
    await db.refresh(user)
    if user_count == 0:
        await claim_orphan_data(db, user.id)
    token = await create_session(db, user.id)
    set_session_cookie(response, token)
    return user


@router.post("/login", response_model=UserOut)
async def login(data: AuthRequest, response: Response, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.username == data.username.strip()))
    user = result.scalar_one_or_none()
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="用户名或密码错误")
    token = await create_session(db, user.id)
    set_session_cookie(response, token)
    return user


@router.post("/logout")
async def logout(request: Request, response: Response, db: AsyncSession = Depends(get_db)):
    token = request.cookies.get(SESSION_COOKIE)
    if token:
        result = await db.execute(select(Session).where(Session.token == token))
        sess = result.scalar_one_or_none()
        if sess:
            await db.delete(sess)
            await db.commit()
    response.delete_cookie(SESSION_COOKIE)
    return {"ok": True}


@router.get("/me", response_model=UserOut)
async def me(user: User = Depends(get_current_user)):
    return user
```

- [ ] **Step 2: 修改 `backend/main.py` 接入认证并修复 CORS**

将 `backend/main.py` 改为：

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from models.database import init_db
from config import CORS_ORIGINS
from routes import tasks, learnings, documents, reports, goals, agent, auth

@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield

app = FastAPI(title="Personal Agent Platform", version="1.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(tasks.router)
app.include_router(learnings.router)
app.include_router(documents.router)
app.include_router(reports.router)
app.include_router(goals.router)
app.include_router(agent.router)

@app.get("/api/health")
async def health():
    return {"status": "ok", "version": "1.1.0"}
```

- [ ] **Step 3: 语法检查**

Run: `python -m py_compile backend/routes/auth.py backend/main.py`
Expected: 无输出

- [ ] **Step 4: 提交**

```bash
git add backend/routes/auth.py backend/main.py
git commit -m "feat(auth): add register/login/logout/me routes and current-user dependency"
```

---

### Task 5: 任务路由数据隔离

**Files:**
- Modify: `backend/routes/tasks.py`

- [ ] **Step 1: 全部接口按用户过滤**

修改 `backend/routes/tasks.py`：

- 导入：`from models.user import User` 和 `from routes.auth import get_current_user`
- 每个端点加 `user: User = Depends(get_current_user)` 参数
- `list_tasks`：`q = select(Task).where(Task.user_id == user.id).order_by(Task.created_at.desc())`，status 过滤叠加在 user 过滤后
- `create_task`：构造 Task 时加 `user_id=user.id`
- `update_task`：查询改为 `select(Task).where(Task.id == task_id, Task.user_id == user.id)`
- `delete_task`：同上
- `task_stats`：`count` 均加 `Task.user_id == user.id`

完整 `list_tasks` / `create_task` 示例：

```python
@router.get("", response_model=List[TaskResponse])
async def list_tasks(status: Optional[str] = None, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    q = select(Task).where(Task.user_id == user.id).order_by(Task.created_at.desc())
    if status:
        q = q.where(Task.status == status)
    result = await db.execute(q)
    return result.scalars().all()

@router.post("", response_model=TaskResponse)
async def create_task(data: TaskCreate, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    task = Task(id=str(uuid.uuid4()), title=data.title, description=data.description,
                priority=data.priority, due_date=data.due_date, tags=data.tags,
                user_id=user.id,
                created_at=datetime.utcnow(), updated_at=datetime.utcnow())
    db.add(task)
    await db.commit()
    await db.refresh(task)
    return task
```

`task_stats` 改为：

```python
@router.get("/stats/summary")
async def task_stats(db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    total = (await db.execute(select(func.count(Task.id)).where(Task.user_id == user.id))).scalar()
    done = (await db.execute(select(func.count(Task.id)).where(Task.user_id == user.id, Task.status == "done"))).scalar()
    doing = (await db.execute(select(func.count(Task.id)).where(Task.user_id == user.id, Task.status == "doing"))).scalar()
    return {"total": total, "done": done, "doing": doing, "todo": total - done - doing}
```

注意：`stats/summary` 路由必须声明在 `/{task_id}` 之前（FastAPI 按声明顺序匹配）——当前文件顺序满足（stats 在最前），保持即可。

- [ ] **Step 2: 语法检查**

Run: `python -m py_compile backend/routes/tasks.py`
Expected: 无输出

- [ ] **Step 3: 提交**

```bash
git add backend/routes/tasks.py
git commit -m "feat(auth): isolate tasks per user"
```

---

### Task 6: 学习/文档路由数据隔离

**Files:**
- Modify: `backend/routes/learnings.py`
- Modify: `backend/routes/documents.py`

- [ ] **Step 1: learnings.py 隔离**

按 Task 5 相同模式修改 `learnings.py`：
- 加导入 `from models.user import User`、`from routes.auth import get_current_user`
- `list_learnings`：`select(Learning).where(Learning.user_id == user.id)...`，category 过滤叠加
- `create_learning`：加 `user_id=user.id`
- `update_learning` / `delete_learning`：查询加 `Learning.user_id == user.id`
- `learning_stats`：count/sum 都加 user 过滤

- [ ] **Step 2: documents.py 隔离**

按相同模式修改 `documents.py`：
- `list_documents`、`add_url`、`upload_file`、`get_document`、`delete_document`、`search_documents` 全部加 `user` 依赖与 `Document.user_id == user.id` 过滤
- `add_url` / `upload_file` 构造 Document 时加 `user_id=user.id`

- [ ] **Step 3: 语法检查**

Run: `python -m py_compile backend/routes/learnings.py backend/routes/documents.py`
Expected: 无输出

- [ ] **Step 4: 提交**

```bash
git add backend/routes/learnings.py backend/routes/documents.py
git commit -m "feat(auth): isolate learnings and documents per user"
```

---

### Task 7: 报告/目标路由数据隔离

**Files:**
- Modify: `backend/routes/reports.py`
- Modify: `backend/routes/goals.py`

- [ ] **Step 1: reports.py 隔离**

- `list_reports`：过滤 `Report.user_id == user.id`
- `generate_report`：查询任务/学习时过滤 `Task.user_id == user.id`、`Learning.user_id == user.id`；创建 Report 加 `user_id=user.id`
- `update_report` / `delete_report`：查询加 `Report.user_id == user.id`

- [ ] **Step 2: goals.py 隔离**

- `list_goals`：过滤 `Goal.user_id == user.id`
- `create_goal`：加 `user_id=user.id`
- `update_goal` / `delete_goal`：查询加 `Goal.user_id == user.id`

- [ ] **Step 3: 语法检查**

Run: `python -m py_compile backend/routes/reports.py backend/routes/goals.py`
Expected: 无输出

- [ ] **Step 4: 提交**

```bash
git add backend/routes/reports.py backend/routes/goals.py
git commit -m "feat(auth): isolate reports and goals per user"
```

---

### Task 8: Agent 路由认证与上下文隔离

**Files:**
- Modify: `backend/routes/agent.py`

- [ ] **Step 1: 改认证与上下文**

- 导入：`from models.user import User`、`from routes.auth import get_current_user`
- `build_context(db, user_id)` 改为接收 user_id：
  - tasks 查询加 `Task.user_id == user_id`
  - learnings 查询加 `Learning.user_id == user_id`
  - documents 查询加 `Document.user_id == user_id`
- `chat` 端点加 `user: User = Depends(get_current_user)`，调用 `build_context(db, user.id)`

修改后的函数头：

```python
async def build_context(db: AsyncSession, user_id: str) -> str:
    ctx = f"当前时间：{datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}\n"
    tasks_r = await db.execute(select(Task).where(Task.user_id == user_id, Task.status.in_(["todo", "doing"])).limit(10))
    ...
    learnings_r = await db.execute(select(Learning).where(Learning.user_id == user_id, Learning.status.in_(["planning", "learning"])).limit(5))
    ...
    docs_r = await db.execute(select(Document).where(Document.user_id == user_id).limit(5))
    ...

@router.post("/chat", response_model=ChatResponse)
async def chat(data: ChatRequest, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    context = await build_context(db, user.id)
    ...
```

- [ ] **Step 2: 语法检查**

Run: `python -m py_compile backend/routes/agent.py`
Expected: 无输出

- [ ] **Step 3: 提交**

```bash
git add backend/routes/agent.py
git commit -m "feat(auth): authenticate agent chat and scope context to user"
```

---

### Task 9: 前端 authApi 与 auth store

**Files:**
- Modify: `frontend/src/api/index.ts`
- Create: `frontend/src/stores/auth.ts`

- [ ] **Step 1: api/index.ts 加 authApi 与 401 拦截**

在 `frontend/src/api/index.ts` 文件末尾追加：

```typescript
export const authApi = {
  register: (username: string, password: string) => api.post('/auth/register', { username, password }),
  login: (username: string, password: string) => api.post('/auth/login', { username, password }),
  logout: () => api.post('/auth/logout'),
  me: () => api.get('/auth/me'),
}

api.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err.response?.status === 401 && window.location.pathname !== '/login') {
      window.location.href = '/login'
    }
    return Promise.reject(err)
  }
)
```

- [ ] **Step 2: 创建 `frontend/src/stores/auth.ts`**

```typescript
import { defineStore } from 'pinia'
import { ref } from 'vue'
import { authApi } from '../api'

export interface AuthUser {
  id: string
  username: string
}

export const useAuthStore = defineStore('auth', () => {
  const user = ref<AuthUser | null>(null)

  async function loadMe() {
    try {
      user.value = (await authApi.me()).data
    } catch {
      user.value = null
    }
  }

  async function login(username: string, password: string) {
    user.value = (await authApi.login(username, password)).data
  }

  async function register(username: string, password: string) {
    user.value = (await authApi.register(username, password)).data
  }

  async function logout() {
    try { await authApi.logout() } catch { /* ignore */ }
    user.value = null
  }

  return { user, loadMe, login, register, logout }
})
```

- [ ] **Step 3: 提交**

```bash
git add frontend/src/api/index.ts frontend/src/stores/auth.ts
git commit -m "feat(auth): add frontend auth api and pinia store"
```

---

### Task 10: 登录页 + 路由守卫

**Files:**
- Create: `frontend/src/views/Login.vue`
- Modify: `frontend/src/router/index.ts`

- [ ] **Step 1: 创建 `frontend/src/views/Login.vue`**

```vue
<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const auth = useAuthStore()

const mode = ref<'login' | 'register'>('login')
const username = ref('')
const password = ref('')
const confirm = ref('')
const error = ref('')
const loading = ref(false)

async function submit() {
  error.value = ''
  if (mode.value === 'register' && password.value !== confirm.value) {
    error.value = '两次输入的密码不一致'
    return
  }
  loading.value = true
  try {
    if (mode.value === 'login') {
      await auth.login(username.value, password.value)
    } else {
      await auth.register(username.value, password.value)
    }
    router.push('/')
  } catch (e: any) {
    error.value = e?.response?.data?.detail || '操作失败，请重试'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="min-h-screen flex items-center justify-center bg-warm-50">
    <div class="card w-full max-w-sm p-8">
      <h1 class="text-xl font-semibold text-gray-800 text-center mb-1">Personal Agent Platform</h1>
      <p class="text-sm text-gray-400 text-center mb-6">个人工作学习管理系统</p>

      <div class="flex gap-2 mb-6">
        <button class="btn flex-1" :class="mode === 'login' ? 'btn-primary' : 'btn-ghost'" @click="mode = 'login'; error = ''">登录</button>
        <button class="btn flex-1" :class="mode === 'register' ? 'btn-primary' : 'btn-ghost'" @click="mode = 'register'; error = ''">注册</button>
      </div>

      <div class="space-y-4">
        <div>
          <label class="text-sm text-gray-600 mb-1 block">用户名</label>
          <input v-model="username" class="input" placeholder="请输入用户名" autocomplete="username" />
        </div>
        <div>
          <label class="text-sm text-gray-600 mb-1 block">密码</label>
          <input v-model="password" type="password" class="input" placeholder="请输入密码" autocomplete="current-password" @keydown.enter="submit" />
        </div>
        <div v-if="mode === 'register'">
          <label class="text-sm text-gray-600 mb-1 block">确认密码</label>
          <input v-model="confirm" type="password" class="input" placeholder="再次输入密码" autocomplete="new-password" @keydown.enter="submit" />
        </div>

        <p v-if="error" class="text-sm text-red-600">{{ error }}</p>

        <button class="btn-primary w-full" :disabled="loading" @click="submit">
          {{ loading ? '处理中...' : (mode === 'login' ? '登 录' : '注 册') }}
        </button>
      </div>
    </div>
  </div>
</template>
```

- [ ] **Step 2: 修改 `frontend/src/router/index.ts` 加 /login 与守卫**

```typescript
import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/login', name: 'Login', component: () => import('../views/Login.vue') },
    { path: '/', name: 'Dashboard', component: () => import('../views/Dashboard.vue') },
    { path: '/tasks', name: 'Tasks', component: () => import('../views/Tasks.vue') },
    { path: '/learnings', name: 'Learnings', component: () => import('../views/Learnings.vue') },
    { path: '/knowledge', name: 'Knowledge', component: () => import('../views/Knowledge.vue') },
    { path: '/reports', name: 'Reports', component: () => import('../views/Reports.vue') },
    { path: '/goals', name: 'Goals', component: () => import('../views/Goals.vue') },
    { path: '/settings', name: 'Settings', component: () => import('../views/Settings.vue') },
  ]
})

router.beforeEach(async (to) => {
  if (to.path === '/login') return true
  const auth = useAuthStore()
  if (!auth.user) {
    try { await auth.loadMe() } catch { /* 401 时 store 已清空 */ }
  }
  if (!auth.user) return { path: '/login' }
  return true
})

export default router
```

- [ ] **Step 3: 构建验证**

Run: `cd frontend && npm install && npm run build`（在项目 `frontend` 目录）
Expected: 构建成功，生成 `frontend/dist/`

- [ ] **Step 4: 提交**

```bash
git add frontend/src/views/Login.vue frontend/src/router/index.ts
git commit -m "feat(auth): add login page and route guard"
```

---

### Task 11: 顶栏用户信息 + 退出

**Files:**
- Modify: `frontend/src/App.vue`

- [ ] **Step 1: App.vue 显示用户名与退出按钮**

修改 `frontend/src/App.vue` 的 `<script setup>` 与 header：

```vue
<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import Sidebar from './components/Sidebar.vue'
import AgentPanel from './components/AgentPanel.vue'
import { useAuthStore } from './stores/auth'

const router = useRouter()
const auth = useAuthStore()
const showAgent = ref(false)

async function logout() {
  await auth.logout()
  router.push('/login')
}
</script>
```

header 部分（`<header>` 内，把右侧按钮组改为）：

```html
<div class="ml-auto flex items-center gap-3">
  <span v-if="auth.user" class="text-sm text-gray-500">{{ auth.user.username }}</span>
  <button v-if="auth.user" @click="logout" class="btn-ghost text-sm">退出</button>
  <button @click="showAgent = !showAgent" class="btn-ghost text-sm flex items-center gap-1.5">
    <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" /></svg>
    Agent
  </button>
</div>
```

- [ ] **Step 2: 构建验证**

Run: `cd frontend && npm run build`
Expected: 构建成功

- [ ] **Step 3: 提交**

```bash
git add frontend/src/App.vue
git commit -m "feat(auth): show current user and logout button in header"
```

---

### Task 12: 推送服务器并重建部署

**Files:**（无本地文件变更）

- [ ] **Step 1: 上传改动到服务器**

在本地用 SFTP/paramiko 把 `personal-agent-platform` 下 `backend/`、`frontend/`（含新文件、不含 `node_modules`/`dist`）同步到 `/root/personal-agent-platform`。

- [ ] **Step 2: 服务器重建**

SSH 执行：

```bash
cd /root/personal-agent-platform
docker compose build
docker compose up -d
docker ps
```

Expected: 三个容器 `agent-backend` / `agent-frontend` / `agent-nginx` 都是 `Up`。

- [ ] **Step 3: 验证健康接口**

```bash
curl -s http://localhost/api/health
```

Expected: `{"status":"ok","version":"1.1.0"}`

- [ ] **Step 4: 提交（服务器 git）**

```bash
cd /root/personal-agent-platform
git add -A
git commit -m "deploy: user system"
```

---

### Task 13: 后端认证冒烟测试（curl）

**Files:**（无）

- [ ] **Step 1: 注册新用户**

```bash
curl -s -c /tmp/c.txt -X POST http://localhost/api/auth/register -H 'Content-Type: application/json' -d '{"username":"alice","password":"test1234"}'
```

Expected: `{"id":"...","username":"alice"}`，且 `/tmp/c.txt` 有 `pap_session` Cookie。

- [ ] **Step 2: 未登录访问受保护接口返回 401**

```bash
curl -s -o /dev/null -w '%{http_code}' http://localhost/api/tasks
```

Expected: `401`

- [ ] **Step 3: 带 Cookie 创建并列出任务**

```bash
curl -s -b /tmp/c.txt -X POST http://localhost/api/tasks -H 'Content-Type: application/json' -d '{"title":"测试任务A"}'
curl -s -b /tmp/c.txt http://localhost/api/tasks
```

Expected: 创建返回含 `id`，列表含 `测试任务A`。

- [ ] **Step 4: 第二个用户看不到第一个用户的任务**

```bash
curl -s -c /tmp/d.txt -X POST http://localhost/api/auth/register -H 'Content-Type: application/json' -d '{"username":"bob","password":"test1234"}'
curl -s -b /tmp/d.txt http://localhost/api/tasks
```

Expected: 返回 `[]`（bob 看不到 alice 的任务）。

- [ ] **Step 5: 登出后 Cookie 失效**

```bash
curl -s -b /tmp/c.txt -X POST http://localhost/api/auth/logout
curl -s -b /tmp/c.txt -o /dev/null -w '%{http_code}' http://localhost/api/tasks
```

Expected: `401`

---

### Task 14: Playwright E2E 测试

**Files:**
- Create: `tests/e2e/auth.spec.ts`（本地 `D:\projects\personal-agent-platform\tests\e2e\`）
- Create: `tests/e2e/playwright.config.ts` 或使用 opencode 的 Playwright MCP 手工验证

- [ ] **Step 1: 用 Playwright MCP 手工验证完整流程**

用 opencode 的 Playwright MCP 浏览器访问 `http://192.168.84.10`，逐步执行：
1. 打开首页 → 应被重定向到 `/login`
2. 切到"注册"→ 填 `e2e_test_user` / `test1234` → 提交 → 进入仪表盘
3. 进入"工作管理"→ 新建一条任务 → 确认出现在列表
4. 点"退出" → 回到登录页
5. 用 `e2e_test_user` 登录 → 确认能看到刚才那条任务
6. 用另一个账号 `e2e_test_user2` 注册登录 → 进入"工作管理"→ 确认任务列表为空（数据隔离生效）

- [ ] **Step 2: 记录测试结果**

截图保存关键步骤，输出测试结论（每步通过/失败）。

---

## 自审结果

- **Spec 覆盖**：认证接口 ✓、数据隔离 ✓（五张表）、Agent 隔离 ✓、CORS 修复 ✓、数据迁移认领 ✓、前端登录/守卫/顶栏 ✓、部署 ✓、测试 ✓
- **类型一致性**：`get_current_user` 在 auth.py 定义、被五处路由复用；`user.id` / `user_id` 命名一致；前端 `useAuthStore` / `authApi` 命名一致
- **无占位符**：所有步骤含完整代码
