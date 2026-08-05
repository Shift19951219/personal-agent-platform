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
