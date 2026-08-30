"""
One-time (or periodic) script: fetches real elevation/slope data (Open Topo
Data) and real recent rainfall/soil moisture (Open-Meteo) for every seeded
risk zone, computes the risk score, and stores results in the DB.

Run after seeding:
    python -m scripts.compute_all_risk_zones

This is the script that actually proves the "real data, not fabricated"
claim -- run it and inspect the printed output before your demo.
"""
import math
import time

from backend.database import SessionLocal
from backend.models.models import RiskZone, HistoricalEvent
from backend.services import data_fetch, risk_model


def nearest_event_distance_km(events, lat, lng):
    if not events:
        return None
    return round(
        min(math.hypot((e.lat - lat) * 111, (e.lng - lng) * 102) for e in events), 2
    )


def main():
    db = SessionLocal()
    try:
        zones = db.query(RiskZone).all()
        events = db.query(HistoricalEvent).all()

        if not zones:
            print("No risk zones found. Run: python -m backend.data.seed_aizawl first.")
            return

        print(f"Computing risk for {len(zones)} zones using LIVE Open-Meteo + Open Topo Data APIs...\n")

        for z in zones:
            print(f"-- {z.name} ({z.lat}, {z.lng}) --")

            weather = data_fetch.get_rainfall_soil(z.lat, z.lng)
            if weather["error"]:
                print(f"   [!] Weather fetch failed: {weather['error']}")

            slope = data_fetch.estimate_slope_deg((z.lat, z.lng))
            if slope is None:
                print("   [!] Slope fetch failed, will show as insufficient data for that factor.")

            dist = nearest_event_distance_km(events, z.lat, z.lng)

            result = risk_model.risk_score(
                rainfall_3day=weather["rainfall_3day"],
                rainfall_7day=weather["rainfall_7day"],
                soil_moisture=weather["soil_moisture"],
                slope_deg=slope,
                dist_to_nearest_event_km=dist,
            )

            z.rainfall_3day = weather["rainfall_3day"]
            z.rainfall_7day = weather["rainfall_7day"]
            z.soil_moisture = weather["soil_moisture"]
            z.slope_deg = slope
            z.dist_to_nearest_event_km = dist
            z.current_score = result["score"]
            z.severity_bucket = result["severity_bucket"]

            print(f"   Rainfall 3d/7d: {weather['rainfall_3day']}mm / {weather['rainfall_7day']}mm")
            print(f"   Soil moisture:  {weather['soil_moisture']}")
            print(f"   Slope:          {slope} deg")
            print(f"   Nearest event:  {dist} km")
            print(f"   -> SCORE: {result['score']}  [{result['severity_bucket']}]")
            if result["missing_fields"]:
                print(f"   [!] Missing fields: {result['missing_fields']}")
            print()

            time.sleep(0.5)  # be polite to the free public APIs

        db.commit()
        print("Done. All zone scores persisted to the database.")

    finally:
        db.close()


if __name__ == "__main__":
    main()
