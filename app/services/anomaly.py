import statistics
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import MetricPoint

async def score_anomaly(session: AsyncSession, service: str, name: str, point: MetricPoint, window: int = 40) -> None:
    q = (
        select(MetricPoint)
        .where(MetricPoint.service == service, MetricPoint.name == name)
        .order_by(MetricPoint.id.desc())
        .limit(window)
    )
    rows = (await session.execute(q)).scalars().all()
    values = [r.value for r in rows if r.id != point.id]
    if len(values) < 10:
        point.is_anomaly = 0
        point.z_score = None
        return

    mean = statistics.fmean(values)
    stdev = statistics.pstdev(values) or 1e-9
    z = (point.value - mean) / stdev
    point.z_score = float(z)
    point.is_anomaly = 1 if abs(z) >= 3.0 else 0
