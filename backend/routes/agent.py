from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from models.database import get_db
from models.task import Task
from models.learning import Learning
from models.document import Document
from models.report import Report
from config import LLM_API_KEY, LLM_BASE_URL, LLM_MODEL
import httpx, json

router = APIRouter(prefix="/api/agent", tags=["agent"])

class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    reply: str
    actions: List[dict] = []

SYSTEM_PROMPT = """你是一个个人工作学习助手。你可以帮助用户：
1. 管理任务：创建任务、查询任务、更新状态
2. 记录学习：创建学习记录、查询学习进度
3. 知识库：搜索文档、总结内容
4. 生成报告：汇总生成周报、月报

当用户要求执行操作时，你返回 JSON 格式：
{"action": "create_task", "params": {"title": "...", "description": "...", "priority": "medium"}}
{"action": "create_learning", "params": {"title": "...", "category": "other"}}
{"action": "search_docs", "params": {"query": "..."}}
{"action": "generate_report", "params": {"type": "weekly"}}
{"action": "query_status", "params": {}}

如果只是聊天，直接回复中文即可。保持温暖、简洁的风格。"""

async def build_context(db: AsyncSession) -> str:
    ctx = ""
    tasks_r = await db.execute(select(Task).where(Task.status.in_(["todo", "doing"])).limit(10))
    tasks = tasks_r.scalars().all()
    if tasks:
        ctx += "当前任务:\n"
        for t in tasks:
            ctx += f"- [{t.status}] {t.title}\n"

    learnings_r = await db.execute(select(Learning).where(Learning.status.in_(["planning", "learning"])).limit(5))
    learnings = learnings_r.scalars().all()
    if learnings:
        ctx += "\n学习计划:\n"
        for l in learnings:
            ctx += f"- [{l.status}] {l.title} ({l.category})\n"

    docs_r = await db.execute(select(Document).limit(5))
    docs = docs_r.scalars().all()
    if docs:
        ctx += "\n最近文档:\n"
        for d in docs:
            ctx += f"- {d.title} ({d.type})\n"
    return ctx

@router.post("/chat", response_model=ChatResponse)
async def chat(data: ChatRequest, db: AsyncSession = Depends(get_db)):
    context = await build_context(db)
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"当前上下文:\n{context}\n\n用户: {data.message}"}
    ]

    if not LLM_API_KEY:
        return ChatResponse(reply=handle_local(messages, data.message))

    try:
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.post(
                f"{LLM_BASE_URL}/chat/completions",
                headers={"Authorization": f"Bearer {LLM_API_KEY}", "Content-Type": "application/json"},
                json={"model": LLM_MODEL, "messages": messages, "temperature": 0.7}
            )
            resp.raise_for_status()
            reply = resp.json()["choices"][0]["message"]["content"]
            return ChatResponse(reply=reply, actions=parse_actions(reply))
    except Exception as e:
        return ChatResponse(reply=f"AI 服务暂不可用: {str(e)}\n\n你可以使用基本功能。")


def handle_local(messages: list, user_msg: str) -> str:
    msg = user_msg.lower()
    if any(w in msg for w in ["任务", "工作", "task", "todo"]):
        return "我可以帮你管理任务。你可以说「帮我创建一个任务：写周报，优先级高」"
    if any(w in msg for w in ["学习", "learn", "笔记"]):
        return "我可以帮你记录学习。试试「记录今天学习了 FastAPI，花了 2 小时」"
    if any(w in msg for w in ["周报", "月报", "年报", "report"]):
        return "我可以帮你生成报告。点击「报告中心」或说「生成本周周报」"
    if any(w in msg for w in ["文档", "知识", "搜索", "search", "doc"]):
        return "知识库功能已就绪。你可以上传文档或添加 URL，我会帮你搜索和总结。"
    return f"你好！我是你的个人助手。我能帮你：\n- 📋 管理任务\n- 📖 记录学习\n- 📚 管理知识库\n- 📄 生成报告\n\n比如你说「帮我看看今天有什么任务」"

def parse_actions(reply: str) -> list:
    try:
        if reply.strip().startswith("{"):
            data = json.loads(reply.strip())
            return [data]
    except:
        pass
    return []
