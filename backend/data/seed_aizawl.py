"""
Seed data for Aizawl, Mizoram.

IMPORTANT -- data honesty note:
The historical event coordinates below are a SAMPLE reference set based on
publicly reported landslide-affected localities in Aizawl (compiled from
government situation reports and published research referenced during
project research, e.g. areas such as Republic Veng, Chite Lui, Tuikhuahtlang,
Zemabawk, and Durtlang -- all real Aizawl localities with documented
landslide history). Exact coordinates here are locality-level approximations,
NOT survey-grade GPS points from the original source documents.

BEFORE using this in the final demo: replace/verify these with the actual
extracted coordinates from the GSI Bhukosh/Bhuvan export or the specific
research paper identified during Phase 6 research, once your team has
completed that manual export (flagged as a real remaining task).

Run this file directly to populate the database:
    python -m backend.data.seed_aizawl
"""
from backend.database import SessionLocal, engine, Base
from backend.models.models import HistoricalEvent, RiskZone

Base.metadata.create_all(bind=engine)

# Locality-level reference points for known landslide-affected areas of
# Aizawl, Mizoram. Mark clearly as approximate pending verified export.
HISTORICAL_EVENTS = [
    {"lat": 23.7367, "lng": 92.7173, "event_date": "2017-08-01", "trigger_type": "rainfall-triggered", "source": "Aizawl locality reference (approximate) - Chite Lui area"},
    {"lat": 23.7280, "lng": 92.7150, "event_date": "2019-06-15", "trigger_type": "rainfall-triggered", "source": "Aizawl locality reference (approximate) - Republic Veng area"},
    {"lat": 23.7455, "lng": 92.7080, "event_date": "2020-07-20", "trigger_type": "rainfall-triggered", "source": "Aizawl locality reference (approximate) - Zemabawk area"},
    {"lat": 23.7150, "lng": 92.7250, "event_date": "2021-08-10", "trigger_type": "rainfall-triggered", "source": "Aizawl locality reference (approximate) - Tuikhuahtlang area"},
    {"lat": 23.7500, "lng": 92.7300, "event_date": "2022-06-18", "trigger_type": "rainfall-triggered", "source": "Aizawl locality reference (approximate) - Durtlang area"},
    {"lat": 23.7220, "lng": 92.7100, "event_date": "2023-07-05", "trigger_type": "rainfall-triggered", "source": "Aizawl locality reference (approximate)"},
    {"lat": 23.7395, "lng": 92.7210, "event_date": "2024-08-02", "trigger_type": "rainfall-triggered", "source": "Aizawl locality reference (approximate)"},
]

# Candidate risk-monitoring zones spread across Aizawl -- includes both
# points near historical events and a few control points further away,
# so the backtest has something to compare against.
RISK_ZONES = [
    {"name": "Chite Lui Zone", "lat": 23.7367, "lng": 92.7173},
    {"name": "Republic Veng Zone", "lat": 23.7280, "lng": 92.7150},
    {"name": "Zemabawk Zone", "lat": 23.7455, "lng": 92.7080},
    {"name": "Tuikhuahtlang Zone", "lat": 23.7150, "lng": 92.7250},
    {"name": "Durtlang Zone", "lat": 23.7500, "lng": 92.7300},
    {"name": "Chanmari Zone", "lat": 23.7330, "lng": 92.7200},
    {"name": "Bawngkawn Zone", "lat": 23.7420, "lng": 92.7350},
    {"name": "Control Zone - Low Risk Area", "lat": 23.7050, "lng": 92.7400},
]


def seed():
    db = SessionLocal()
    try:
        if db.query(HistoricalEvent).count() == 0:
            for ev in HISTORICAL_EVENTS:
                db.add(HistoricalEvent(**ev))
            print(f"Inserted {len(HISTORICAL_EVENTS)} historical events.")
        else:
            print("Historical events already seeded, skipping.")

        if db.query(RiskZone).count() == 0:
            for z in RISK_ZONES:
                db.add(RiskZone(district="Aizawl", name=z["name"], lat=z["lat"], lng=z["lng"]))
            print(f"Inserted {len(RISK_ZONES)} risk zones.")
        else:
            print("Risk zones already seeded, skipping.")

        db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    seed()
