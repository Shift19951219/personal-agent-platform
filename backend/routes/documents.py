from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from models.database import get_db
from models.document import Document
from models.user import User
from routes.auth import get_current_user
from search_engine import search_documents
from config import UPLOAD_DIR
import uuid, os, httpx, re
from bs4 import BeautifulSoup

router = APIRouter(prefix="/api/documents", tags=["documents"])

class URLAdd(BaseModel):
    url: str
    tags: List[str] = []


def extract_ole_text(file_path: str) -> str:
    try:
        import olefile
        ole = olefile.OleFileIO(file_path)
        if not ole.exists("WordDocument"):
            ole.close()
            return ""
        raw = ole.openstream("WordDocument").read()
        ole.close()
        parts = []
        i = 0
        while i < len(raw) - 1:
            if raw[i] == 0x0d and i + 2 < len(raw) and raw[i+1] == 0x00:
                i += 2
                chunk = bytearray()
                while i < len(raw) - 1:
                    lo, hi = raw[i], raw[i+1]
                    if lo == 0x0d and hi == 0x00:
                        break
                    chunk.append(lo)
                    chunk.append(hi)
                    i += 2
                try:
                    text = chunk.decode("utf-16-le")
                    text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', '', text)
                    if len(text.strip()) > 1:
                        parts.append(text)
                except Exception:
                    pass
            else:
                i += 1
        result = "\n".join(parts)
        return result[:50000] if len(result) > 20 else ""
    except Exception:
        return ""


@router.get("")
async def list_documents(type: Optional[str] = None, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    q = select(Document).where(Document.user_id == user.id).order_by(Document.created_at.desc())
    if type:
        q = q.where(Document.type == type)
    result = await db.execute(q)
    return result.scalars().all()

@router.post("/url")
async def add_url(data: URLAdd, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    try:
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.get(data.url, follow_redirects=True)
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, "html.parser")
            for tag in soup(["script", "style", "nav", "footer"]):
                tag.decompose()
            text = soup.get_text(separator="\n", strip=True)
            title = soup.title.string if soup.title else data.url
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to fetch URL: {str(e)}")

    doc = Document(id=str(uuid.uuid4()), title=str(title)[:500], type="url",
                   original_url=data.url, content_text=text[:50000],
                   tags=data.tags, user_id=user.id,
                   created_at=datetime.utcnow(), updated_at=datetime.utcnow())
    db.add(doc)
    await db.commit()
    await db.refresh(doc)
    return doc

@router.post("/upload")
async def upload_file(file: UploadFile = File(...), db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    file_path = os.path.join(UPLOAD_DIR, f"{uuid.uuid4()}_{file.filename}")
    content = await file.read()
    with open(file_path, "wb") as f:
        f.write(content)

    ext = file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
    text = ""
    if ext == "pdf":
        from PyPDF2 import PdfReader
        from PyPDF2.errors import PdfReadError
        try:
            reader = PdfReader(file_path)
            text = "\n".join((p.extract_text() or "") for p in reader.pages)[:50000]
        except Exception:
            try:
                from pdfminer.high_level import extract_text as pm_extract
                text = pm_extract(file_path)[:50000]
            except Exception:
                text = ""
    elif ext == "docx":
        from docx import Document as DocxDocument
        from docx.opc.exceptions import PackageNotFoundError
        try:
            d = DocxDocument(file_path)
            text = "\n".join(p.text for p in d.paragraphs)[:50000]
        except PackageNotFoundError:
            text = extract_ole_text(file_path)
            if not text:
                os.remove(file_path)
                raise HTTPException(status_code=400, detail="无法解析此文件内容，请用 Word 或 WPS 另存为 .docx 格式后重试")
    elif ext in ("md", "txt"):
        text = content.decode("utf-8", errors="replace")[:50000]
    elif ext == "doc":
        raise HTTPException(status_code=400, detail="不支持旧版 .doc 格式，请转换为 .docx 后上传")
    else:
        raise HTTPException(status_code=400, detail=f"不支持的文件格式：.{ext}，支持 .pdf / .docx / .md / .txt")

    doc = Document(id=str(uuid.uuid4()), title=file.filename, type=ext or "other",
                   file_path=file_path, content_text=text, tags=[],
                   user_id=user.id,
                   created_at=datetime.utcnow(), updated_at=datetime.utcnow())
    db.add(doc)
    await db.commit()
    await db.refresh(doc)
    return doc

@router.get("/{doc_id}")
async def get_document(doc_id: str, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    q = select(Document).where(Document.id == doc_id, Document.user_id == user.id)
    result = await db.execute(q)
    doc = result.scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Not found")
    return doc

@router.delete("/{doc_id}")
async def delete_document(doc_id: str, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    q = select(Document).where(Document.id == doc_id, Document.user_id == user.id)
    result = await db.execute(q)
    doc = result.scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Not found")
    await db.delete(doc)
    await db.commit()
    return {"ok": True}

@router.get("/search/semantic")
async def search_docs_semantic(q: str, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    stmt = select(Document).where(Document.user_id == user.id).order_by(Document.created_at.desc()).limit(100)
    result = await db.execute(stmt)
    all_docs = result.scalars().all()
    if not q.strip():
        return all_docs[:10]
    return search_documents(q, all_docs[:100], top_k=10)
