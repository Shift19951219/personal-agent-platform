from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase
from config import DATABASE_URL
import os

engine = create_async_engine(DATABASE_URL, echo=False)
async_session = async_sessionmaker(engine, expire_on_commit=False)

class Base(DeclarativeBase):
    pass

async def get_db() -> AsyncSession:
    async with async_session() as session:
        yield session

async def init_db():
    os.makedirs("./data", exist_ok=True)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        for table in ("tasks", "learnings", "documents", "reports", "goals"):
            rows = await conn.exec_driver_sql(f"PRAGMA table_info({table})")
            names = [r[1] for r in rows]
            if "user_id" not in names:
                await conn.exec_driver_sql(f"ALTER TABLE {table} ADD COLUMN user_id VARCHAR(36)")
        rows = await conn.exec_driver_sql("PRAGMA table_info(learnings)")
        names = [r[1] for r in rows]
        if "file_path" not in names:
            await conn.exec_driver_sql("ALTER TABLE learnings ADD COLUMN file_path VARCHAR(1000) DEFAULT ''")
        rows = await conn.exec_driver_sql("PRAGMA table_info(users)")
        names = [r[1] for r in rows]
        if "role" not in names:
            await conn.exec_driver_sql("ALTER TABLE users ADD COLUMN role VARCHAR(20) DEFAULT 'user'")
            await conn.exec_driver_sql("UPDATE users SET role = 'admin' WHERE id = (SELECT MIN(id) FROM users)")
