from sqlalchemy import select, desc, and_
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import timedelta

from app.models import LogEvent, MetricPoint

async def correlated_anomalies_for_incident(session: AsyncSession, incident_id: int, window_minutes: int = 10, limit: int = 25):
    logs = (await session.execute(
        select(LogEvent).where(LogEvent.incident_id == incident_id).order_by(desc(LogEvent.ts)).limit(200)
    )).scalars().all()

    if not logs:
        return []

    ts_max = max(l.ts for l in logs)
    ts_min = min(l.ts for l in logs)
    start = ts_min - timedelta(minutes=window_minutes)
    end = ts_max + timedelta(minutes=window_minutes)

    anomalies = (await session.execute(
        select(MetricPoint)
        .where(and_(MetricPoint.ts >= start, MetricPoint.ts <= end, MetricPoint.is_anomaly == 1))
        .order_by(desc(MetricPoint.ts))
        .limit(limit)
    )).scalars().all()

    return anomalies
