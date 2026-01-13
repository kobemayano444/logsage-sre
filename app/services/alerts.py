import json
import requests
from app.core.settings import settings

def send_slack_alert(*, incident_id: int, service: str, title: str, severity_score: float, log_count: int) -> bool:
    if not settings.slack_webhook_url:
        return False
    payload = {
        "text": f"🚨 LogSage Incident #{incident_id} ({service})\n*Severity:* {severity_score:.1f}  |  *Logs:* {log_count}\n*Title:* {title}"
    }
    try:
        r = requests.post(
            settings.slack_webhook_url,
            data=json.dumps(payload),
            headers={"Content-Type": "application/json"},
            timeout=5
        )
        return 200 <= r.status_code < 300
    except Exception:
        return False
