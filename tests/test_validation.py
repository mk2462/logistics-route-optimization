import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from route_optimizer.validation import validate_stops_df, InvalidStopsError


def make_df(rows):
    return pd.DataFrame(rows)


def test_valid_df_passes_and_coerces_lat_lon_to_float():
    df = make_df(
        [
            {"name": "Depot", "lat": "40.0", "lon": "-74.0"},
            {"name": "Stop 1", "lat": 40.1, "lon": -74.1},
        ]
    )
    result = validate_stops_df(df)
    assert result["lat"].dtype.kind == "f"
    assert result["lon"].dtype.kind == "f"
    assert len(result) == 2


def test_missing_required_column_raises():
    df = make_df([{"name": "Depot", "lat": 40.0}])  # no 'lon'
    with pytest.raises(InvalidStopsError, match="lon"):
        validate_stops_df(df)


def test_too_few_rows_raises():
    df = make_df([{"name": "Depot", "lat": 40.0, "lon": -74.0}])
    with pytest.raises(InvalidStopsError, match="at least 2 stops"):
        validate_stops_df(df)


def test_non_numeric_lat_raises():
    df = make_df(
        [
            {"name": "Depot", "lat": "not-a-number", "lon": -74.0},
            {"name": "Stop 1", "lat": 40.1, "lon": -74.1},
        ]
    )
    with pytest.raises(InvalidStopsError, match="non-numeric"):
        validate_stops_df(df)


def test_out_of_range_lat_raises():
    df = make_df(
        [
            {"name": "Depot", "lat": 999.0, "lon": -74.0},
            {"name": "Stop 1", "lat": 40.1, "lon": -74.1},
        ]
    )
    with pytest.raises(InvalidStopsError, match="valid range"):
        validate_stops_df(df)


def test_out_of_range_lon_raises():
    df = make_df(
        [
            {"name": "Depot", "lat": 40.0, "lon": -999.0},
            {"name": "Stop 1", "lat": 40.1, "lon": -74.1},
        ]
    )
    with pytest.raises(InvalidStopsError, match="valid range"):
        validate_stops_df(df)


def test_empty_name_raises():
    df = make_df(
        [
            {"name": "  ", "lat": 40.0, "lon": -74.0},
            {"name": "Stop 1", "lat": 40.1, "lon": -74.1},
        ]
    )
    with pytest.raises(InvalidStopsError, match="non-empty"):
        validate_stops_df(df)
