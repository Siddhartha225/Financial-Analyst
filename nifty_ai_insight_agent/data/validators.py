from __future__ import annotations

from collections.abc import Iterable

import pandas as pd

from nifty_ai_insight_agent.core.errors import DataValidationError

REQUIRED_COLUMNS = ("date", "open", "high", "low", "close", "volume")
NUMERIC_COLUMNS = ("open", "high", "low", "close", "volume")


def normalize_columns(data: pd.DataFrame) -> pd.DataFrame:
    normalized = data.copy()
    normalized.columns = [str(column).strip().lower().replace(" ", "_") for column in data.columns]
    return normalized


def validate_price_data(data: pd.DataFrame, minimum_records: int = 30) -> pd.DataFrame:
    """Validate and normalize OHLCV price data."""

    if data.empty:
        raise DataValidationError("No stock records were provided.")

    normalized = normalize_columns(data)
    missing = [column for column in REQUIRED_COLUMNS if column not in normalized.columns]
    if missing:
        raise DataValidationError(f"Missing required columns: {', '.join(missing)}.")

    normalized["date"] = pd.to_datetime(normalized["date"], errors="coerce")
    if normalized["date"].isna().any():
        raise DataValidationError("One or more date values could not be parsed.")

    for column in NUMERIC_COLUMNS:
        normalized[column] = pd.to_numeric(normalized[column], errors="coerce")

    if normalized[list(NUMERIC_COLUMNS)].isna().any().any():
        raise DataValidationError("Price and volume columns must contain numeric values.")

    if (normalized[["open", "high", "low", "close"]] <= 0).any().any():
        raise DataValidationError("Open, high, low, and close prices must be positive.")

    if (normalized["volume"] < 0).any():
        raise DataValidationError("Volume cannot be negative.")

    if len(normalized) < minimum_records:
        raise DataValidationError(
            f"At least {minimum_records} records are required; received {len(normalized)}."
        )

    normalized = normalized.sort_values("date").drop_duplicates(subset=["date"], keep="last")
    return normalized.reset_index(drop=True)


def records_to_dataframe(records: Iterable[dict[str, object]], minimum_records: int = 30) -> pd.DataFrame:
    return validate_price_data(pd.DataFrame.from_records(records), minimum_records=minimum_records)

