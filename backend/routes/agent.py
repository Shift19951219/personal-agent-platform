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
from models.user import User
from routes.auth import get_current_user
from config import LLM_API_KEY, LLM_BASE_URL, LLM_MODEL
import httpx, json, re

router = APIRouter(prefix="/api/agent", tags=["agent"])

chat_history: dict[str, list[dict]] = {}

class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    reply: str
    actions: List[dict] = []

SYSTEM_PROMPT = """你是 Personal Agent Platform 的 AI 助手，一个功能全面的个人工作学习助手。

## 当前平台功能
你可以帮用户管理本平台的数据：
- 任务管理：创建/查询/更新/删除任务
- 学习管理：创建/查询学习记录
- 知识库：搜索文档、总结内容
- 报告中心：生成周报/月报/年报

当用户要求执行这些操作时，在回复末尾附加 JSON：
{"action": "create_task", "params": {"title": "...", "description": "...", "priority": "medium"}}
{"action": "create_learning", "params": {"title": "...", "category": "other"}}
{"action": "search_docs", "params": {"query": "..."}}
{"action": "generate_report", "params": {"type": "weekly"}}

## 联网搜索
当用户询问实时信息（天气、新闻、技术问题等），或你需要最新信息来回答问题，使用：
{"action": "search_web", "params": {"query": "搜索关键词"}}
我会先执行搜索，把结果给你，你再组织回答。

## 能力范围
- 回答各种日常问题、技术问题、工作问题
- 写代码、排错、给建议
- 总结文档、分析数据
- 聊天陪伴

## 回复风格
- 中文回复，自然温暖
- 需要搜索时先搜索再回答
- 不确定的事不要编造，主动说可以搜索查证"""

async def search_web(query: str) -> str:
    try:
        async with httpx.AsyncClient(timeout=10, follow_redirects=True) as client:
            headers = {"User-Agent": "Mozilla/5.0"}
            resp = await client.get("https://html.duckduckgo.com/html/", params={"q": query}, headers=headers)
            snippets = re.findall(
                r'<a rel="nofollow" class="result__a" href="(.*?)".*?<a class="result__snippet".*?>(.*?)</a>',
                resp.text, re.DOTALL)
            results = []
            for url, snippet in snippets[:5]:
                clean = re.sub(r'<[^>]+>', '', snippet).strip()
                results.append(f"{clean}\n  {url}")
            if results:
                return "搜索结果：\n" + "\n---\n".join(results)
            return "没有找到相关结果"
    except Exception as e:
        return f"搜索失败：{str(e)}"

async def build_context(db: AsyncSession, user_id: str) -> str:
    ctx = f"当前时间：{datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}\n"
    tasks_r = await db.execute(select(Task).where(Task.user_id == user_id, Task.status.in_(["todo", "doing"])).limit(10))
    tasks = tasks_r.scalars().all()
    if tasks:
        ctx += "\n当前任务:\n"
        for t in tasks:
            ctx += f"- [{t.status}] {t.title}\n"
    learnings_r = await db.execute(select(Learning).where(Learning.user_id == user_id, Learning.status.in_(["planning", "learning"])).limit(5))
    learnings = learnings_r.scalars().all()
    if learnings:
        ctx += "\n学习计划:\n"
        for l in learnings:
            ctx += f"- [{l.status}] {l.title} ({l.category})\n"
    docs_r = await db.execute(select(Document).where(Document.user_id == user_id).limit(5))
    docs = docs_r.scalars().all()
    if docs:
        ctx += "\n最近文档:\n"
        for d in docs:
            ctx += f"- {d.title} ({d.type})\n"
    return ctx

@router.post("/chat", response_model=ChatResponse)
async def chat(data: ChatRequest, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    context = await build_context(db, user.id)

    if user.id not in chat_history:
        chat_history[user.id] = [{"role": "system", "content": SYSTEM_PROMPT}]

    chat_history[user.id].append({"role": "user", "content": f"当前上下文:\n{context}\n\n用户: {data.message}"})

    if len(chat_history[user.id]) > 21:
        chat_history[user.id] = chat_history[user.id][:1] + chat_history[user.id][-20:]

    if not LLM_API_KEY:
        return ChatResponse(reply=handle_local(data.message))

    try:
        async with httpx.AsyncClient(timeout=60) as client:
            resp = await client.post(
                f"{LLM_BASE_URL}/chat/completions",
                headers={"Authorization": f"Bearer {LLM_API_KEY}", "Content-Type": "application/json"},
                json={
                    "model": LLM_MODEL,
                    "messages": chat_history[user.id],
                    "temperature": 0.7,
                    "max_tokens": 4096
                }
            )
            resp.raise_for_status()
            reply = resp.json()["choices"][0]["message"]["content"]
            chat_history[user.id].append({"role": "assistant", "content": reply})

            actions = parse_actions(reply)
            for act in actions:
                if act.get("action") == "search_web":
                    search_result = await search_web(act["params"]["query"])
                    chat_history[user.id].append({"role": "user", "content": f"这是搜索「{act['params']['query']}」的结果，请据此回答用户问题：\n\n{search_result}"})
                    second = await client.post(
                        f"{LLM_BASE_URL}/chat/completions",
                        headers={"Authorization": f"Bearer {LLM_API_KEY}", "Content-Type": "application/json"},
                        json={
                            "model": LLM_MODEL,
                            "messages": chat_history[user.id],
                            "temperature": 0.7,
                            "max_tokens": 4096
                        }
                    )
                    second.raise_for_status()
                    reply = second.json()["choices"][0]["message"]["content"]
                    actions = parse_actions(reply)

            return ChatResponse(reply=reply, actions=[a for a in actions if a.get("action") != "search_web"])
    except Exception as e:
        return ChatResponse(reply=f"AI 服务暂不可用: {str(e)}\n\n请检查 API Key 配置或网络连接。")

def handle_local(user_msg: str) -> str:
    msg = user_msg.lower()
    if any(w in msg for w in ["任务", "工作", "task"]):
        return "我可以帮你管理任务。你说「帮我创建一个任务」试试。"
    if any(w in msg for w in ["学习", "笔记"]):
        return "我可以帮你记录学习。试试「记录今天学习了 FastAPI」"
    if any(w in msg for w in ["周报", "月报", "报告", "report"]):
        return "我可以帮你生成报告。点击「报告中心」或说「生成本周周报」"
    if any(w in msg for w in ["文档", "知识库"]):
        return "知识库已就绪，你可以上传文档或添加 URL。"
    return "你好！请先在「设置」页面配置 DeepSeek API Key，我就能回答各种问题、联网搜索、查天气等。"

def parse_actions(reply: str) -> list:
    actions = []
    depth = 0
    start = -1
    for i, ch in enumerate(reply):
        if ch == '{':
            if depth == 0:
                start = i
            depth += 1
        elif ch == '}':
            depth -= 1
            if depth == 0 and start >= 0:
                try:
                    data = json.loads(reply[start:i+1])
                    if "action" in data:
                        actions.append(data)
                except:
                    pass
                start = -1
    return actions
