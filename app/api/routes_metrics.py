from fastapi import APIRouter
from app.core.db import SessionLocal
from app.models import MetricPoint
from app.api.schemas import MetricIngest
from app.services.anomaly import score_anomaly
from datetime import datetime

router = APIRouter()

@router.post("/metrics/ingest")
async def ingest_metric(payload: MetricIngest):
    async with SessionLocal() as session:
        pt = MetricPoint(
            ts=payload.ts or datetime.utcnow(),
            service=payload.service,
            name=payload.name,
            value=float(payload.value),
        )
        session.add(pt)
        await session.commit()
        await session.refresh(pt)

        await score_anomaly(session, payload.service, payload.name, pt)
        await session.commit()

        return {
            "id": pt.id,
            "ts": pt.ts,
            "service": pt.service,
            "name": pt.name,
            "value": pt.value,
            "is_anomaly": bool(pt.is_anomaly),
            "z_score": pt.z_score,
        }
