import random
import time
import requests
from datetime import datetime, timedelta

BASE = "http://127.0.0.1:8000/api/v1"

services = ["auth", "orders", "payments", "search", "tracking"]
error_templates = [
    "NullPointerException at {cls}.{fn}({cls}.java:{line})",
    "Database timeout after 5000ms on query SELECT * FROM users WHERE id=0{n}",
    "Upstream 502 from dependency {dep} while calling /v1/{route}",
    "Redis connection refused at 10.0.0.0{n}:6379",
    "JWT signature invalid for token id=0{n}",
    "Rate limit exceeded for ip=192.168.0.0{n}",
    "OutOfMemoryError: Java heap space in {cls}",
]

def post_log(level, service, message, ts=None):
    payload = {"level": level, "service": service, "message": message, "ts": ts, "trace_id": None}
    r = requests.post(f"{BASE}/logs/ingest", json=payload, timeout=5)
    r.raise_for_status()

def post_metric(service, name, value, ts=None):
    payload = {"service": service, "name": name, "value": value, "ts": ts}
    r = requests.post(f"{BASE}/metrics/ingest", json=payload, timeout=5)
    r.raise_for_status()

def main():
    now = datetime.utcnow()

    for i in range(140):
        ts = (now - timedelta(seconds=(140 - i) * 5)).isoformat()
        for svc in services:
            base_lat = random.uniform(0.18, 0.42)
            base_err = random.uniform(0.002, 0.015)
            cpu = random.uniform(0.25, 0.55)

            if i in (110, 118) and svc in ("orders", "payments"):
                base_lat *= 4.8
                base_err *= 7.0
            if i in (128,) and svc in ("auth",):
                cpu *= 3.7

            post_metric(svc, "latency_p95", base_lat, ts)
            post_metric(svc, "error_rate", base_err, ts)
            post_metric(svc, "cpu", cpu, ts)

    for _ in range(280):
        svc = random.choice(services)
        lvl = random.choice(["INFO", "INFO", "INFO", "WARN", "ERROR"])
        if lvl == "ERROR":
            tmpl = random.choice(error_templates)
            msg = tmpl.format(
                cls=random.choice(["OrderService", "AuthFilter", "PaymentGateway", "SearchIndex", "Tracker"]),
                fn=random.choice(["handle", "validate", "process", "dispatch", "execute"]),
                line=random.randint(40, 240),
                n=random.randint(10, 99),
                dep=random.choice(["stripe", "inventory-api", "geo-service"]),
                route=random.choice(["charge", "token", "orders", "search", "status"]),
            )
        elif lvl == "WARN":
            msg = f"Slow request on /api/{random.choice(['orders','login','search','pay'])} took {random.randint(650, 2400)}ms"
        else:
            msg = f"Request completed {random.choice(['200','201','204'])} on /api/{random.choice(['orders','login','search','pay'])}"

        post_log(lvl, svc, msg, datetime.utcnow().isoformat())
        time.sleep(0.01)

    for _ in range(110):
        post_log("ERROR", "orders", "Database timeout after 5000ms on query SELECT * FROM orders WHERE customer_id=0123", datetime.utcnow().isoformat())
        time.sleep(0.006)

    print("✅ Sample data sent. Open http://127.0.0.1:8000")

if __name__ == "__main__":
    main()
