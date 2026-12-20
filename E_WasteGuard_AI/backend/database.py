"""
Database layer for E-WasteGuard AI.

Uses SQLAlchemy ORM. Defaults to SQLite for local development but the
models/engine setup here is standard SQLAlchemy Core/ORM, so pointing
EWG_DATABASE_URL at a PostgreSQL DSN (e.g. postgresql+psycopg2://...) works
without any code changes ("PostgreSQL-ready architecture").
"""
from datetime import datetime, timezone

from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, JSON
from sqlalchemy.orm import declarative_base, sessionmaker, Session

from backend.config import DATABASE_URL

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class ScanRecord(Base):
    """One row per analyzed image (a 'scan')."""

    __tablename__ = "scan_history"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc), index=True)
    image_name = Column(String(255), nullable=False)  # sanitized filename only, no full path
    detected_components = Column(JSON, nullable=False)  # list of per-detection dicts
    confidence = Column(Float, nullable=False)  # highest confidence among detections
    risk_level = Column(String(32), nullable=False)  # overall worst-case risk for the scan
    recovery_category = Column(String(32), nullable=False)  # overall dominant category
    estimated_value = Column(Float, nullable=True)  # sum of indicative recovery values
    processing_time = Column(Float, nullable=False)  # seconds
    model_mode = Column(String(16), nullable=False, default="demo")  # "custom" | "demo"

    def to_dict(self):
        return {
            "id": self.id,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
            "image_name": self.image_name,
            "detected_components": self.detected_components,
            "confidence": self.confidence,
            "risk_level": self.risk_level,
            "recovery_category": self.recovery_category,
            "estimated_value": self.estimated_value,
            "processing_time": self.processing_time,
            "model_mode": self.model_mode,
        }


def init_db() -> None:
    """Create all tables if they don't already exist."""
    Base.metadata.create_all(bind=engine)


def get_db():
    """FastAPI dependency that yields a DB session and closes it afterwards."""
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()
