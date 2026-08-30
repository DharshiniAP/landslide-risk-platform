"""
ORM models for the Landslide Early Warning System.

Tables:
- risk_zones: current computed risk per monitored point/zone
- historical_events: known past landslide events (real data, Aizawl/Mizoram)
- rainfall_cache: pre-fetched rainfall + soil moisture readings (Open-Meteo)
- field_reports: citizen/field-officer submitted geo-tagged reports
- alerts: log of alerts fired (mode = 'real' or 'simulated')
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.sql import func

from backend.database import Base


class RiskZone(Base):
    __tablename__ = "risk_zones"

    id = Column(Integer, primary_key=True, index=True)
    district = Column(String, default="Aizawl")
    name = Column(String, nullable=True)          # human-readable zone label
    lat = Column(Float, nullable=False)
    lng = Column(Float, nullable=False)
    current_score = Column(Float, default=0.0)     # 0-100
    severity_bucket = Column(String, default="unknown")  # low/medium/high/critical
    rainfall_3day = Column(Float, nullable=True)
    rainfall_7day = Column(Float, nullable=True)
    soil_moisture = Column(Float, nullable=True)
    slope_deg = Column(Float, nullable=True)
    dist_to_nearest_event_km = Column(Float, nullable=True)
    last_updated = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class HistoricalEvent(Base):
    __tablename__ = "historical_events"

    id = Column(Integer, primary_key=True, index=True)
    lat = Column(Float, nullable=False)
    lng = Column(Float, nullable=False)
    event_date = Column(String, nullable=True)     # kept as string (YYYY-MM-DD) for simplicity
    trigger_type = Column(String, nullable=True)    # e.g. "rainfall-triggered"
    fatalities = Column(Integer, default=0)
    source = Column(String, nullable=True)          # citation for data honesty


class RainfallCache(Base):
    __tablename__ = "rainfall_cache"

    id = Column(Integer, primary_key=True, index=True)
    lat = Column(Float, nullable=False)
    lng = Column(Float, nullable=False)
    date = Column(String, nullable=False)
    rainfall_mm = Column(Float, nullable=True)
    soil_moisture = Column(Float, nullable=True)


class FieldReport(Base):
    __tablename__ = "field_reports"

    id = Column(Integer, primary_key=True, index=True)
    lat = Column(Float, nullable=False)
    lng = Column(Float, nullable=False)
    photo_url = Column(String, nullable=True)
    description = Column(String, nullable=True)
    reporter_role = Column(String, default="citizen")  # citizen / field_officer
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    synced_status = Column(String, default="synced")   # pending / synced (client sets this)


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    zone_id = Column(Integer, ForeignKey("risk_zones.id"), nullable=False)
    message = Column(String, nullable=False)
    sent_at = Column(DateTime(timezone=True), server_default=func.now())
    mode = Column(String, default="simulated")   # 'real' or 'simulated' -- demo honesty
