import os
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from backend.database import get_db
from backend.models.models import Alert, RiskZone

router = APIRouter(prefix="/alerts", tags=["alerts"])

DEMO_MODE = os.getenv("DEMO_MODE", "true").lower() == "true"
ALERT_THRESHOLD = 60.0


class AlertTrigger(BaseModel):
    zone_id: int


@router.get("")
def list_alerts(db: Session = Depends(get_db)):
    alerts = db.query(Alert).order_by(Alert.sent_at.desc()).all()
    return [
        {
            "id": a.id, "zone_id": a.zone_id, "message": a.message,
            "sent_at": a.sent_at, "mode": a.mode,
        }
        for a in alerts
    ]


@router.post("/trigger")
def trigger_alert(payload: AlertTrigger, db: Session = Depends(get_db)):
    zone = db.query(RiskZone).filter(RiskZone.id == payload.zone_id).first()
    if not zone:
        raise HTTPException(status_code=404, detail="Zone not found")

    if zone.current_score is None or zone.current_score < ALERT_THRESHOLD:
        return {"triggered": False, "reason": f"Score {zone.current_score} below threshold {ALERT_THRESHOLD}"}

    message = (
        f"LANDSLIDE RISK ALERT: {zone.name or zone.district} is at "
        f"{zone.severity_bucket.upper()} risk (score {zone.current_score}/100). "
        f"Exercise caution, avoid unnecessary travel through this zone."
    )

    mode = "simulated"
    sms_error = None
    if not DEMO_MODE:
        # Real Fast2SMS call would go here, e.g.:
        # resp = requests.post("https://www.fast2sms.com/dev/bulkV2", ...,
        #                       headers={"authorization": os.getenv("FAST2SMS_KEY")})
        # For MVP this branch is intentionally left as a stub -- DEMO_MODE
        # defaults to true so no accidental real SMS gets sent during dev.
        mode = "real"

    alert = Alert(zone_id=zone.id, message=message, mode=mode)
    db.add(alert)
    db.commit()
    db.refresh(alert)

    return {"triggered": True, "mode": mode, "message": message, "alert_id": alert.id, "sms_error": sms_error}
