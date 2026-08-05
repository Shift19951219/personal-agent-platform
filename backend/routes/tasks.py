from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from models.database import get_db
from models.task import Task
from models.user import User
from routes.auth import get_current_user
import uuid

router = APIRouter(prefix="/api/tasks", tags=["tasks"])

class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, description="任务标题")
    description: str = ""
    priority: str = "medium"
    due_date: Optional[datetime] = None
    tags: List[str] = []

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    priority: Optional[str] = None
    due_date: Optional[datetime] = None
    time_spent_minutes: Optional[int] = None
    tags: Optional[List[str]] = None

class TaskResponse(BaseModel):
    id: str
    title: str
    description: str
    status: str
    priority: str
    start_date: Optional[datetime]
    due_date: Optional[datetime]
    completed_at: Optional[datetime]
    time_spent_minutes: int
    tags: list
    report_id: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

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

@router.put("/{task_id}", response_model=TaskResponse)
async def update_task(task_id: str, data: TaskUpdate, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    q = select(Task).where(Task.id == task_id, Task.user_id == user.id)
    result = await db.execute(q)
    task = result.scalar_one_or_none()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    update_data = data.model_dump(exclude_unset=True)
    if data.status == "done" and task.status != "done":
        update_data["completed_at"] = datetime.utcnow()
    for k, v in update_data.items():
        setattr(task, k, v)
    task.updated_at = datetime.utcnow()
    await db.commit()
    await db.refresh(task)
    return task

@router.delete("/{task_id}")
async def delete_task(task_id: str, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    q = select(Task).where(Task.id == task_id, Task.user_id == user.id)
    result = await db.execute(q)
    task = result.scalar_one_or_none()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    await db.delete(task)
    await db.commit()
    return {"ok": True}

@router.get("/stats/summary")
async def task_stats(db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    total = (await db.execute(select(func.count(Task.id)).where(Task.user_id == user.id))).scalar()
    done = (await db.execute(select(func.count(Task.id)).where(Task.user_id == user.id, Task.status == "done"))).scalar()
    doing = (await db.execute(select(func.count(Task.id)).where(Task.user_id == user.id, Task.status == "doing"))).scalar()
    return {"total": total, "done": done, "doing": doing, "todo": total - done - doing}
