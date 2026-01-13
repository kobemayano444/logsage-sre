# LogSage (SRE Edition) — Incident Triage + Correlation + Alerts

Upgrades included:
- Log clustering into incidents (TF-IDF + MiniBatchKMeans)
- Metric anomaly detection (rolling z-score)
- Incident ↔ metric correlation (auto-attaches anomalies around incident timeframe)
- Optional Slack alert routing with dedup + severity threshold
- Simple web dashboard

## Run locally
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open: http://127.0.0.1:8000

## Demo data
```bash
python scripts/generate_sample_data.py
```

## Optional: Slack alerts
Create `.env` and set:
- `LOGSAGE_SLACK_WEBHOOK_URL=...`
- `LOGSAGE_ALERT_SEVERITY_THRESHOLD=4.0`

If not set, the app still works; it just won't send alerts.

## API
- POST `/api/v1/logs/ingest`
- POST `/api/v1/metrics/ingest`
- GET  `/api/v1/incidents`
- GET  `/api/v1/incidents/{incident_id}`  (includes correlated anomalies)
- GET  `/api/v1/incidents/{incident_id}/correlation`
- GET  `/api/v1/search?q=...`
