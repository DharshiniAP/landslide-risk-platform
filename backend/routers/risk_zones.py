from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models.models import RiskZone, HistoricalEvent
from backend.services import risk_model, data_fetch
import math

router = APIRouter(prefix="/risk-zones", tags=["risk-zones"])


def _nearest_event_distance_km(db: Session, lat: float, lng: float) -> float | None:
    events = db.query(HistoricalEvent).all()
    if not events:
        return None
    best = min(
        math.hypot((e.lat - lat) * 111, (e.lng - lng) * 102)  # rough km/degree at this latitude
        for e in events
    )
    return round(best, 2)


@router.get("")
def list_risk_zones(db: Session = Depends(get_db)):
    zones = db.query(RiskZone).all()
    return [
        {
            "id": z.id,
            "district": z.district,
            "name": z.name,
            "lat": z.lat,
            "lng": z.lng,
            "current_score": z.current_score,
            "severity_bucket": z.severity_bucket,
            "last_updated": z.last_updated,
        }
        for z in zones
    ]


@router.get("/{zone_id}")
def get_risk_zone_detail(zone_id: int, db: Session = Depends(get_db)):
    z = db.query(RiskZone).filter(RiskZone.id == zone_id).first()
    if not z:
        raise HTTPException(status_code=404, detail="Zone not found")
    return {
        "id": z.id,
        "district": z.district,
        "name": z.name,
        "lat": z.lat,
        "lng": z.lng,
        "current_score": z.current_score,
        "severity_bucket": z.severity_bucket,
        "rainfall_3day": z.rainfall_3day,
        "rainfall_7day": z.rainfall_7day,
        "soil_moisture": z.soil_moisture,
        "slope_deg": z.slope_deg,
        "dist_to_nearest_event_km": z.dist_to_nearest_event_km,
        "last_updated": z.last_updated,
    }


@router.post("/{zone_id}/recompute")
def recompute_zone(zone_id: int, db: Session = Depends(get_db)):
    """
    Pulls fresh rainfall/soil data (live API call) + previously-estimated
    slope, recomputes the risk score, and persists it. Slope is expensive
    to refetch every time (extra API call) so it's cached on the zone from
    the initial seed/compute pass -- see scripts/compute_all_risk_zones.py.
    """
    z = db.query(RiskZone).filter(RiskZone.id == zone_id).first()
    if not z:
        raise HTTPException(status_code=404, detail="Zone not found")

    weather = data_fetch.get_rainfall_soil(z.lat, z.lng)
    dist = _nearest_event_distance_km(db, z.lat, z.lng)

    result = risk_model.risk_score(
        rainfall_3day=weather["rainfall_3day"],
        rainfall_7day=weather["rainfall_7day"],
        soil_moisture=weather["soil_moisture"],
        slope_deg=z.slope_deg,
        dist_to_nearest_event_km=dist,
    )

    z.rainfall_3day = weather["rainfall_3day"]
    z.rainfall_7day = weather["rainfall_7day"]
    z.soil_moisture = weather["soil_moisture"]
    z.dist_to_nearest_event_km = dist
    z.current_score = result["score"] if result["score"] is not None else z.current_score
    z.severity_bucket = result["severity_bucket"]
    db.commit()

    return {"zone_id": zone_id, "result": result, "weather_source_error": weather["error"]}
