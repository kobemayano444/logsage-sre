from sqlalchemy import Integer, String, DateTime, Text, Float
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime
from app.core.db import Base

class Incident(Base):
    __tablename__ = "incidents"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)

    service: Mapped[str] = mapped_column(String(64), index=True)
    title: Mapped[str] = mapped_column(String(200))
    sample_message: Mapped[str] = mapped_column(Text)

    log_count: Mapped[int] = mapped_column(Integer, default=0)
    severity_score: Mapped[float] = mapped_column(Float, default=0.0)

    alerted: Mapped[int] = mapped_column(Integer, default=0)
