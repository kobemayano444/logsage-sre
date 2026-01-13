import math
from collections import defaultdict
from sqlalchemy import select, func, update
from sqlalchemy.ext.asyncio import AsyncSession
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import MiniBatchKMeans

from app.core.settings import settings
from app.models import LogEvent, Incident
from app.services.alerts import send_slack_alert

def _normalize_msg(service: str, level: str, message: str) -> str:
    m = message.lower()
    out = []
    for ch in m:
        out.append(ch if not ch.isdigit() else "0")
    m = "".join(out)
    return f"{service} {level} {m}"

async def maybe_recluster(session: AsyncSession) -> None:
    unassigned = (await session.execute(
        select(func.count()).select_from(LogEvent).where(LogEvent.incident_id.is_(None))
    )).scalar_one()

    if unassigned < settings.min_cluster_recompute:
        return

    rows = (await session.execute(
        select(LogEvent).order_by(LogEvent.id.desc()).limit(2500)
    )).scalars().all()

    if len(rows) < 10:
        return

    corpus = [_normalize_msg(r.service, r.level, r.message) for r in rows]
    vectorizer = TfidfVectorizer(max_features=7000, ngram_range=(1, 2))
    X = vectorizer.fit_transform(corpus)

    k = max(2, min(settings.cluster_k, int(math.sqrt(len(rows)))))
    model = MiniBatchKMeans(n_clusters=k, random_state=42, batch_size=256)
    labels = model.fit_predict(X)

    cluster_to_ids = defaultdict(list)
    for r, lbl in zip(rows, labels):
        cluster_to_ids[int(lbl)].append(r.id)

    created = []
    for log_ids in cluster_to_ids.values():
        rep = next((r for r in rows if r.id == log_ids[0]), None)
        if rep is None:
            continue

        title = f"{rep.service}: {rep.message[:90].strip()}"
        severity = min(10.0, 2.0 + 0.02 * len(log_ids))

        inc = Incident(
            service=rep.service,
            title=title,
            sample_message=rep.message,
            log_count=len(log_ids),
            severity_score=severity,
            alerted=0,
        )
        session.add(inc)
        await session.flush()

        await session.execute(update(LogEvent).where(LogEvent.id.in_(log_ids)).values(incident_id=inc.id))
        created.append(inc)

    await session.commit()

    # Alert routing + dedup
    for inc in created:
        if inc.alerted == 1:
            continue
        if inc.severity_score < settings.alert_severity_threshold:
            continue

        ok = send_slack_alert(
            incident_id=inc.id,
            service=inc.service,
            title=inc.title,
            severity_score=inc.severity_score,
            log_count=inc.log_count,
        )
        if ok:
            await session.execute(update(Incident).where(Incident.id == inc.id).values(alerted=1))
            await session.commit()
