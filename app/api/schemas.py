from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List

class LogIngest(BaseModel):
    ts: Optional[datetime] = None
    level: str = Field(default="ERROR")
    service: str
    message: str
    trace_id: Optional[str] = None

class MetricIngest(BaseModel):
    ts: Optional[datetime] = None
    service: str
    name: str
    value: float

class IncidentOut(BaseModel):
    id: int
    created_at: datetime
    service: str
    title: str
    sample_message: str
    log_count: int
    severity_score: float
    alerted: int

class LogOut(BaseModel):
    id: int
    ts: datetime
    level: str
    service: str
    message: str
    trace_id: Optional[str]
    incident_id: Optional[int]

class CorrelatedAnomaly(BaseModel):
    ts: datetime
    service: str
    name: str
    value: float
    z_score: float | None

class IncidentDetail(BaseModel):
    incident: IncidentOut
    logs: List[LogOut]
    correlated_anomalies: List[CorrelatedAnomaly]
