"""Validation for user-uploaded stop data. Raises friendly, user-facing errors."""
import pandas as pd

REQUIRED_COLUMNS = {"name", "lat", "lon"}
LAT_RANGE = (-90.0, 90.0)
LON_RANGE = (-180.0, 180.0)


class InvalidStopsError(ValueError):
    """Raised when uploaded stop data fails validation. Message is user-facing."""


def validate_stops_df(df: pd.DataFrame) -> pd.DataFrame:
    """Validates a stops DataFrame and returns a copy with lat/lon coerced to float.

    Raises InvalidStopsError (with a friendly message meant to be shown
    directly to the user) if the data is missing required columns, has
    fewer than 2 rows, has non-numeric or out-of-range lat/lon, or has a
    missing/empty stop name.
    """
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise InvalidStopsError(
            f"Missing required column(s): {', '.join(sorted(missing))}. "
            "Expected at least: name, lat, lon."
        )

    if len(df) < 2:
        raise InvalidStopsError(
            "Need at least 2 stops (including the depot) to compute a route."
        )

    df = df.copy()
    for col, (lo, hi) in (("lat", LAT_RANGE), ("lon", LON_RANGE)):
        numeric = pd.to_numeric(df[col], errors="coerce")
        if numeric.isna().any():
            raise InvalidStopsError(
                f"Column '{col}' contains non-numeric value(s). Every stop needs a valid {col}."
            )
        if (numeric < lo).any() or (numeric > hi).any():
            raise InvalidStopsError(
                f"Column '{col}' has value(s) outside the valid range ({lo} to {hi})."
            )
        df[col] = numeric

    if df["name"].isna().any() or (df["name"].astype(str).str.strip() == "").any():
        raise InvalidStopsError("Every stop needs a non-empty 'name'.")

    return df
