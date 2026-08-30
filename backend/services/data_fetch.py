"""
Real, free, no-key-required external data sources:
- Open-Meteo Historical Weather API: rainfall + soil moisture
- Open Topo Data (SRTM 30m): elevation, used to derive slope

Both confirmed free/keyless as of Aug 2026 research. No paid services used.
"""
import requests
from datetime import date, timedelta

OPEN_METEO_URL = "https://archive-api.open-meteo.com/v1/archive"
OPEN_METEO_FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
OPEN_TOPO_DATA_URL = "https://api.opentopodata.org/v1/srtm30m"


def get_rainfall_soil(lat: float, lng: float, days_back: int = 7) -> dict:
    """
    Fetch recent rainfall (mm/day) and soil moisture for a coordinate.
    Uses the forecast endpoint's 'past_days' param, since we want
    up-to-recent data for a live risk score, not deep historical archive.

    Returns dict with rainfall_3day (mm), rainfall_7day (mm),
    soil_moisture (0-1 fraction, most recent reading).
    On failure, returns all-None values -- caller must handle gracefully,
    never fabricate a value.
    """
    params = {
        "latitude": lat,
        "longitude": lng,
        "daily": "precipitation_sum",
        "hourly": "soil_moisture_0_to_1cm",
        "past_days": min(days_back, 7),
        "forecast_days": 1,
        "timezone": "auto",
    }
    try:
        resp = requests.get(OPEN_METEO_FORECAST_URL, params=params, timeout=15)
        resp.raise_for_status()
        data = resp.json()

        daily_precip = data.get("daily", {}).get("precipitation_sum", [])
        # daily_precip covers past_days + forecast_days; drop the forecast day
        past_precip = daily_precip[:-1] if len(daily_precip) > 1 else daily_precip
        rainfall_3day = sum(p for p in past_precip[-3:] if p is not None) if past_precip else None
        rainfall_7day = sum(p for p in past_precip if p is not None) if past_precip else None

        hourly_soil = data.get("hourly", {}).get("soil_moisture_0_to_1cm", [])
        soil_moisture = None
        for v in reversed(hourly_soil):
            if v is not None:
                soil_moisture = v
                break

        return {
            "rainfall_3day": round(rainfall_3day, 1) if rainfall_3day is not None else None,
            "rainfall_7day": round(rainfall_7day, 1) if rainfall_7day is not None else None,
            "soil_moisture": round(soil_moisture, 3) if soil_moisture is not None else None,
            "source": "open-meteo",
            "error": None,
        }
    except (requests.RequestException, ValueError, KeyError) as exc:
        return {
            "rainfall_3day": None,
            "rainfall_7day": None,
            "soil_moisture": None,
            "source": "open-meteo",
            "error": str(exc),
        }


def get_elevation_points(points: list[tuple[float, float]]) -> list[dict]:
    """
    Fetch elevation (meters) for a list of (lat, lng) points via Open Topo
    Data's public SRTM 30m endpoint. Batches up to 100 points per call
    (API limit on the public instance).
    """
    results = []
    batch_size = 100
    for i in range(0, len(points), batch_size):
        batch = points[i:i + batch_size]
        locations = "|".join(f"{lat},{lng}" for lat, lng in batch)
        try:
            resp = requests.get(OPEN_TOPO_DATA_URL, params={"locations": locations}, timeout=20)
            resp.raise_for_status()
            data = resp.json()
            for res in data.get("results", []):
                results.append({
                    "lat": res["location"]["lat"],
                    "lng": res["location"]["lng"],
                    "elevation_m": res.get("elevation"),
                })
        except (requests.RequestException, ValueError, KeyError) as exc:
            for lat, lng in batch:
                results.append({"lat": lat, "lng": lng, "elevation_m": None, "error": str(exc)})
    return results


def estimate_slope_deg(center: tuple[float, float], offset_deg: float = 0.001) -> float | None:
    """
    Estimate slope at a point by sampling elevation at the center and
    one offset point (~100m away), then computing rise/run.
    This is a simplified single-direction slope estimate -- adequate
    for MVP risk scoring, not a substitute for proper DEM-based slope
    analysis (which would sample multiple directions).
    """
    lat, lng = center
    points = [(lat, lng), (lat + offset_deg, lng)]
    elevations = get_elevation_points(points)

    if any(e.get("elevation_m") is None for e in elevations):
        return None

    e0 = elevations[0]["elevation_m"]
    e1 = elevations[1]["elevation_m"]
    horizontal_distance_m = offset_deg * 111_000  # approx meters per degree latitude
    rise = abs(e1 - e0)
    if horizontal_distance_m == 0:
        return None
    slope_rad = __import__("math").atan(rise / horizontal_distance_m)
    return round(__import__("math").degrees(slope_rad), 2)
