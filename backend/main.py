from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager
from models.database import init_db
from config import CORS_ORIGINS, UPLOAD_DIR
from routes import tasks, learnings, documents, reports, goals, agent, auth, admin
import os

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
app.include_router(admin.router)
app.include_router(tasks.router)
app.include_router(learnings.router)
app.include_router(documents.router)
app.include_router(reports.router)
app.include_router(goals.router)
app.include_router(agent.router)

@app.get("/api/files/{filename:path}")
async def download_file(filename: str):
    file_path = os.path.join(os.path.abspath(UPLOAD_DIR), filename)
    if not os.path.exists(file_path) or not os.path.isfile(file_path):
        raise HTTPException(status_code=404, detail="Not Found")
    if not os.path.abspath(file_path).startswith(os.path.abspath(UPLOAD_DIR)):
        raise HTTPException(status_code=403, detail="Forbidden")
    return FileResponse(file_path, headers={"Content-Disposition": "inline"})

@app.get("/api/health")
async def health():
    return {"status": "ok", "version": "1.1.0"}
