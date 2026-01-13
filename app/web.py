from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import select, desc
from app.core.db import SessionLocal
from app.models import Incident, MetricPoint

templates = Jinja2Templates(directory="app/templates")
web_router = APIRouter()

@web_router.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    async with SessionLocal() as session:
        incidents = (await session.execute(
            select(Incident).order_by(desc(Incident.severity_score), desc(Incident.created_at)).limit(10)
        )).scalars().all()

        anomalies = (await session.execute(
            select(MetricPoint).where(MetricPoint.is_anomaly == 1).order_by(desc(MetricPoint.ts)).limit(12)
        )).scalars().all()

    return templates.TemplateResponse("index.html", {"request": request, "incidents": incidents, "anomalies": anomalies})

@web_router.get("/incidents", response_class=HTMLResponse)
async def incidents_page(request: Request):
    async with SessionLocal() as session:
        incidents = (await session.execute(
            select(Incident).order_by(desc(Incident.severity_score), desc(Incident.created_at)).limit(80)
        )).scalars().all()
    return templates.TemplateResponse("incidents.html", {"request": request, "incidents": incidents})
