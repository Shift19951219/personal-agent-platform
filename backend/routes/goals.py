from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from models.database import get_db
from models.goal import Goal
from models.user import User
from routes.auth import get_current_user
import uuid

router = APIRouter(prefix="/api/goals", tags=["goals"])

class GoalCreate(BaseModel):
    title: str = Field(..., min_length=1)
    description: str = ""
    type: str = "work"
    target_metric: float = 100.0
    start_date: datetime
    end_date: datetime

class GoalUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    current_value: Optional[float] = None
    target_metric: Optional[float] = None
    status: Optional[str] = None

@router.get("")
async def list_goals(type: Optional[str] = None, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    q = select(Goal).where(Goal.user_id == user.id).order_by(Goal.created_at.desc())
    if type:
        q = q.where(Goal.type == type)
    result = await db.execute(q)
    return result.scalars().all()

@router.post("")
async def create_goal(data: GoalCreate, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    goal = Goal(id=str(uuid.uuid4()), title=data.title, description=data.description,
                type=data.type, target_metric=data.target_metric,
                start_date=data.start_date, end_date=data.end_date,
                user_id=user.id,
                created_at=datetime.utcnow(), updated_at=datetime.utcnow())
    db.add(goal)
    await db.commit()
    await db.refresh(goal)
    return goal

@router.put("/{goal_id}")
async def update_goal(goal_id: str, data: GoalUpdate, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    q = select(Goal).where(Goal.id == goal_id, Goal.user_id == user.id)
    result = await db.execute(q)
    goal = result.scalar_one_or_none()
    if not goal:
        raise HTTPException(status_code=404, detail="Not found")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(goal, k, v)
    goal.updated_at = datetime.utcnow()
    await db.commit()
    await db.refresh(goal)
    return goal

@router.delete("/{goal_id}")
async def delete_goal(goal_id: str, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    q = select(Goal).where(Goal.id == goal_id, Goal.user_id == user.id)
    result = await db.execute(q)
    goal = result.scalar_one_or_none()
    if not goal:
        raise HTTPException(status_code=404, detail="Not found")
    await db.delete(goal)
    await db.commit()
    return {"ok": True}
