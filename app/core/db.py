import os
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from app.core.settings import settings

os.makedirs("data", exist_ok=True)

engine = create_async_engine(settings.sqlite_url, echo=False, future=True)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)

class Base(DeclarativeBase):
    pass

async def init_db():
    from app.models import log_event, metric_point, incident  # noqa
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
