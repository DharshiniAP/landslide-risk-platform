from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models.models import RiskZone, HistoricalEvent
from backend.services import risk_model

router = APIRouter(prefix="/backtest", tags=["backtest"])


@router.get("")
def run_backtest(db: Session = Depends(get_db)):
    """
    Honest, small-sample backtest -- see risk_model.backtest() for why
    this reports a plain hit-count rather than precision/recall/F1.
    Requires risk zones to already have current_score computed
    (run scripts/compute_all_risk_zones.py first).
    """
    zones = db.query(RiskZone).filter(RiskZone.current_score.isnot(None)).all()
    events = db.query(HistoricalEvent).all()

    zones_scored = [{"lat": z.lat, "lng": z.lng, "score": z.current_score} for z in zones]
    events_list = [{"lat": e.lat, "lng": e.lng} for e in events]

    result = risk_model.backtest(events_list, zones_scored)
    return result
