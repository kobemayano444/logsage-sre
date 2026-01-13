import os
from pydantic import BaseModel

class Settings(BaseModel):
    sqlite_url: str = "sqlite+aiosqlite:///./data/logsage.db"
    cluster_k: int = 8
    min_cluster_recompute: int = 50

    slack_webhook_url: str | None = os.getenv("LOGSAGE_SLACK_WEBHOOK_URL") or None
    alert_severity_threshold: float = float(os.getenv("LOGSAGE_ALERT_SEVERITY_THRESHOLD") or 4.0)

settings = Settings()
