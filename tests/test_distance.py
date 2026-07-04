import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from route_optimizer.distance import haversine_km, estimate_time_minutes


def test_same_point_is_zero_distance():
    assert haversine_km(40.7128, -74.0060, 40.7128, -74.0060) == 0.0


def test_known_distance_nyc_to_boston():
    # Known great-circle distance NYC <-> Boston is ~306 km.
    d = haversine_km(40.7128, -74.0060, 42.3601, -71.0589)
    assert 290 <= d <= 320


def test_estimate_time_minutes_basic():
    # 30 km at the default 30 km/h assumption = 60 minutes.
    assert math.isclose(estimate_time_minutes(30.0, speed_kmh=30.0), 60.0)


def test_estimate_time_minutes_rejects_nonpositive_speed():
    try:
        estimate_time_minutes(10.0, speed_kmh=0)
        assert False, "expected ValueError"
    except ValueError:
        pass
