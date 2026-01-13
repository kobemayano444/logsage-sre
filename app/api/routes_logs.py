from fastapi import APIRouter
from app.core.db import SessionLocal
from app.models import LogEvent
from app.api.schemas import LogIngest, LogOut
from app.services.clustering import maybe_recluster
from datetime import datetime

router = APIRouter()

@router.post("/logs/ingest", response_model=LogOut)
async def ingest_log(payload: LogIngest):
    async with SessionLocal() as session:
        ev = LogEvent(
            ts=payload.ts or datetime.utcnow(),
            level=payload.level.upper(),
            service=payload.service,
            message=payload.message,
            trace_id=payload.trace_id,
        )
        session.add(ev)
        await session.commit()
        await session.refresh(ev)

        await maybe_recluster(session)

        return LogOut(
            id=ev.id,
            ts=ev.ts,
            level=ev.level,
            service=ev.service,
            message=ev.message,
            trace_id=ev.trace_id,
            incident_id=ev.incident_id,
        )
