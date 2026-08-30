from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel

from backend.database import get_db
from backend.models.models import FieldReport

router = APIRouter(prefix="/field-reports", tags=["field-reports"])


class FieldReportIn(BaseModel):
    lat: float
    lng: float
    photo_url: str | None = None
    description: str | None = None
    reporter_role: str = "citizen"
    synced_status: str = "synced"


@router.get("")
def list_field_reports(db: Session = Depends(get_db)):
    reports = db.query(FieldReport).order_by(FieldReport.timestamp.desc()).all()
    return [
        {
            "id": r.id,
            "lat": r.lat,
            "lng": r.lng,
            "photo_url": r.photo_url,
            "description": r.description,
            "reporter_role": r.reporter_role,
            "timestamp": r.timestamp,
            "synced_status": r.synced_status,
        }
        for r in reports
    ]


@router.post("")
def submit_field_report(report: FieldReportIn, db: Session = Depends(get_db)):
    """
    Accepts a field report from the offline-capable PWA form. The client
    is responsible for queuing this locally (IndexedDB/Dexie) while offline
    and calling this endpoint once connectivity returns (Background Sync).
    """
    db_report = FieldReport(**report.dict())
    db.add(db_report)
    db.commit()
    db.refresh(db_report)
    return {"id": db_report.id, "status": "received"}
