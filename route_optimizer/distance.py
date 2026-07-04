"""Great-circle distance calculations."""
import math

EARTH_RADIUS_KM = 6371.0

# Assumption for MVP time estimates -- not measured real-world data.
AVERAGE_SPEED_KMH = 30.0


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance between two lat/lon points, in kilometers."""
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return 2 * EARTH_RADIUS_KM * math.asin(math.sqrt(min(1.0, a)))


def estimate_time_minutes(distance_km: float, speed_kmh: float = AVERAGE_SPEED_KMH) -> float:
    """Estimated travel time in minutes, assuming a constant average speed.

    speed_kmh is an MVP assumption for demo purposes, not measured data.
    """
    if speed_kmh <= 0:
        raise ValueError("speed_kmh must be positive")
    return (distance_km / speed_kmh) * 60.0
