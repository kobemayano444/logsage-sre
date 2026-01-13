from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.api.routes import router as api_router
from app.core.db import init_db
from app.web import web_router

app = FastAPI(title="LogSage (SRE Edition)", version="0.2.0")

app.mount("/static", StaticFiles(directory="app/static"), name="static")
app.include_router(api_router, prefix="/api/v1")
app.include_router(web_router)

@app.on_event("startup")
async def startup():
    await init_db()
