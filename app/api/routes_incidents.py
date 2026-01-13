from fastapi import APIRouter, Query, HTTPException
from sqlalchemy import select, desc
from app.core.db import SessionLocal
from app.models import Incident, LogEvent
from app.api.schemas import IncidentOut, IncidentDetail, LogOut, CorrelatedAnomaly
from app.services.correlation import correlated_anomalies_for_incident

router = APIRouter()

@router.get("/incidents", response_model=list[IncidentOut])
async def list_incidents(limit: int = 25):
    async with SessionLocal() as session:
        rows = (await session.execute(
            select(Incident).order_by(desc(Incident.severity_score), desc(Incident.created_at)).limit(limit)
        )).scalars().all()
        return [IncidentOut(
            id=r.id,
            created_at=r.created_at,
            service=r.service,
            title=r.title,
            sample_message=r.sample_message,
            log_count=r.log_count,
            severity_score=r.severity_score,
            alerted=r.alerted,
        ) for r in rows]

@router.get("/incidents/{incident_id}", response_model=IncidentDetail)
async def get_incident(incident_id: int, limit_logs: int = 80):
    async with SessionLocal() as session:
        inc = (await session.execute(select(Incident).where(Incident.id == incident_id))).scalar_one_or_none()
        if not inc:
            raise HTTPException(status_code=404, detail="Incident not found")

        logs = (await session.execute(
            select(LogEvent).where(LogEvent.incident_id == incident_id).order_by(desc(LogEvent.ts)).limit(limit_logs)
        )).scalars().all()

        anomalies = await correlated_anomalies_for_incident(session, incident_id)

        return IncidentDetail(
            incident=IncidentOut(
                id=inc.id,
                created_at=inc.created_at,
                service=inc.service,
                title=inc.title,
                sample_message=inc.sample_message,
                log_count=inc.log_count,
                severity_score=inc.severity_score,
                alerted=inc.alerted,
            ),
            logs=[LogOut(
                id=l.id,
                ts=l.ts,
                level=l.level,
                service=l.service,
                message=l.message,
                trace_id=l.trace_id,
                incident_id=l.incident_id,
            ) for l in logs],
            correlated_anomalies=[CorrelatedAnomaly(
                ts=a.ts,
                service=a.service,
                name=a.name,
                value=a.value,
                z_score=a.z_score,
            ) for a in anomalies],
        )

@router.get("/incidents/{incident_id}/correlation")
async def correlation(incident_id: int):
    async with SessionLocal() as session:
        inc = (await session.execute(select(Incident).where(Incident.id == incident_id))).scalar_one_or_none()
        if not inc:
            raise HTTPException(status_code=404, detail="Incident not found")

        anomalies = await correlated_anomalies_for_incident(session, incident_id, window_minutes=15, limit=50)
        return [{
            "ts": a.ts,
            "service": a.service,
            "name": a.name,
            "value": a.value,
            "z_score": a.z_score,
        } for a in anomalies]

@router.get("/search")
async def search(q: str = Query(min_length=2), limit: int = 30):
    async with SessionLocal() as session:
        like = f"%{q}%"
        rows = (await session.execute(
            select(LogEvent).where(LogEvent.message.like(like)).order_by(desc(LogEvent.ts)).limit(limit)
        )).scalars().all()
        return [{
            "id": r.id,
            "ts": r.ts,
            "level": r.level,
            "service": r.service,
            "message": r.message,
            "incident_id": r.incident_id,
        } for r in rows]
