from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from typing import Optional
from datetime import datetime, timedelta
from models.database import get_db
from models.report import Report
from models.task import Task
from models.learning import Learning
from models.user import User
from routes.auth import get_current_user
import uuid, json

router = APIRouter(prefix="/api/reports", tags=["reports"])

class ReportGenerate(BaseModel):
    type: str  # weekly, monthly, yearly

class ReportUpdate(BaseModel):
    content: Optional[str] = None

def get_period_range(report_type: str):
    now = datetime.utcnow()
    if report_type == "weekly":
        start = now - timedelta(days=now.weekday() + 7)
        end = start + timedelta(days=7)
    elif report_type == "monthly":
        start = now.replace(day=1) - timedelta(days=1)
        start = start.replace(day=1)
        end = (start.replace(day=28) + timedelta(days=4)).replace(day=1)
    else:  # yearly
        start = datetime(now.year - 1, 1, 1)
        end = datetime(now.year, 1, 1)
    return start, end

@router.get("")
async def list_reports(type: Optional[str] = None, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    q = select(Report).where(Report.user_id == user.id).order_by(Report.generated_at.desc())
    if type:
        q = q.where(Report.type == type)
    result = await db.execute(q)
    return result.scalars().all()

@router.post("/generate")
async def generate_report(data: ReportGenerate, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    start, end = get_period_range(data.type)

    tasks_result = await db.execute(
        select(Task).where(Task.user_id == user.id, Task.updated_at >= start, Task.updated_at < end))
    tasks = tasks_result.scalars().all()

    learnings_result = await db.execute(
        select(Learning).where(Learning.user_id == user.id, Learning.updated_at >= start, Learning.updated_at < end))
    learnings = learnings_result.scalars().all()

    tasks_done = [t for t in tasks if t.status == "done"]
    tasks_summary = {
        "total": len(tasks), "done": len(tasks_done),
        "doing": len([t for t in tasks if t.status == "doing"]),
        "items": [{"title": t.title, "status": t.status, "time_spent": t.time_spent_minutes} for t in tasks[:20]]
    }

    learnings_done = [l for l in learnings if l.status == "done"]
    learnings_summary = {
        "total": len(learnings), "done": len(learnings_done),
        "total_minutes": sum(l.time_spent_minutes for l in learnings),
        "items": [{"title": l.title, "category": l.category, "status": l.status} for l in learnings[:20]]
    }

    period_label = {"weekly": "周报", "monthly": "月报", "yearly": "年报"}.get(data.type, "报告")
    content = f"""# {period_label} ({start.strftime("%Y-%m-%d")} ~ {end.strftime("%Y-%m-%d")})

## 工作总结

- 总任务数：{tasks_summary['total']}
- 已完成：{tasks_summary['done']}
- 进行中：{tasks_summary['doing']}

### 详细任务
"""
    for t in tasks[:20]:
        icon = "✅" if t.status == "done" else ("🔄" if t.status == "doing" else "⬜")
        content += f"- {icon} {t.title} (耗时: {t.time_spent_minutes}min)\n"

    content += f"\n## 学习总结\n\n- 总学习项：{learnings_summary['total']}\n- 已完成：{learnings_summary['done']}\n- 总学习时长：{learnings_summary['total_minutes']} 分钟\n\n"
    for l in learnings[:20]:
        icon = "✅" if l.status == "done" else ("🔄" if l.status == "learning" else "📋")
        content += f"- {icon} {l.title} ({l.category})\n"

    report = Report(id=str(uuid.uuid4()), type=data.type, period_start=start, period_end=end,
                    content=content, tasks_summary=tasks_summary, learnings_summary=learnings_summary,
                    user_id=user.id, generated_at=datetime.utcnow())
    db.add(report)
    await db.commit()
    await db.refresh(report)
    return report

@router.put("/{report_id}")
async def update_report(report_id: str, data: ReportUpdate, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    q = select(Report).where(Report.id == report_id, Report.user_id == user.id)
    result = await db.execute(q)
    report = result.scalar_one_or_none()
    if not report:
        raise HTTPException(status_code=404, detail="Not found")
    if data.content is not None:
        report.content = data.content
    await db.commit()
    await db.refresh(report)
    return report

@router.delete("/{report_id}")
async def delete_report(report_id: str, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    q = select(Report).where(Report.id == report_id, Report.user_id == user.id)
    result = await db.execute(q)
    report = result.scalar_one_or_none()
    if not report:
        raise HTTPException(status_code=404, detail="Not found")
    await db.delete(report)
    await db.commit()
    return {"ok": True}
