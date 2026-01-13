from fastapi import APIRouter
from app.api.routes_logs import router as logs_router
from app.api.routes_metrics import router as metrics_router
from app.api.routes_incidents import router as incidents_router

router = APIRouter()
router.include_router(logs_router, tags=["logs"])
router.include_router(metrics_router, tags=["metrics"])
router.include_router(incidents_router, tags=["incidents"])
