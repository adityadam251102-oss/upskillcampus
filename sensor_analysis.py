"""NumPy and Pandas practice: analyze a small synthetic IoT sensor dataset.

The included readings are synthetic training data, not real UCT device data.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

REQUIRED_COLUMNS = {
    "timestamp",
    "sensor_id",
    "temperature_c",
    "humidity_pct",
    "battery_pct",
}
NUMERIC_COLUMNS = ["temperature_c", "humidity_pct", "battery_pct"]


def load_and_clean_data(csv_path: str | Path) -> pd.DataFrame:
    """Load CSV data, validate columns, parse types, and handle missing values."""
    path = Path(csv_path)
    if not path.is_file():
        raise FileNotFoundError(f"Input CSV not found: {path}")

    df = pd.read_csv(path)
    missing_columns = REQUIRED_COLUMNS.difference(df.columns)
    if missing_columns:
        raise ValueError(
            "CSV is missing required columns: " + ", ".join(sorted(missing_columns))
        )

    df = df.copy()
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    df["sensor_id"] = df["sensor_id"].astype("string").str.strip()
    df["sensor_id"] = df["sensor_id"].replace("", pd.NA)

    for column in NUMERIC_COLUMNS:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    # A row without its timestamp or sensor identifier cannot be grouped reliably.
    df = df.dropna(subset=["timestamp", "sensor_id"]).copy()
    if df.empty:
        raise ValueError("No valid rows remain after timestamp and sensor ID checks.")

    # Use the column median for missing numeric readings; all-empty columns are invalid.
    for column in NUMERIC_COLUMNS:
        median_value = df[column].median()
        if pd.isna(median_value):
            raise ValueError(f"Column '{column}' contains no usable numeric values.")
        df[column] = df[column].fillna(float(median_value))

    # NumPy vectorized operations: derived values and conditional labels.
    df["temperature_f"] = (df["temperature_c"].to_numpy(dtype=float) * 9 / 5) + 32
    df["temperature_status"] = np.where(
        df["temperature_c"].to_numpy(dtype=float) >= 30.0, "High", "Normal"
    )
    df["low_battery"] = df["battery_pct"].to_numpy(dtype=float) < 20.0

    return df.sort_values(["timestamp", "sensor_id"]).reset_index(drop=True)


def calculate_numpy_metrics(df: pd.DataFrame) -> dict[str, float | int]:
    """Calculate descriptive statistics from NumPy arrays."""
    if df.empty:
        raise ValueError("Cannot calculate metrics for an empty DataFrame.")

    temperatures = df["temperature_c"].to_numpy(dtype=float)
    humidity = df["humidity_pct"].to_numpy(dtype=float)

    return {
        "record_count": int(temperatures.size),
        "temperature_mean_c": round(float(np.mean(temperatures)), 2),
        "temperature_min_c": round(float(np.min(temperatures)), 2),
        "temperature_max_c": round(float(np.max(temperatures)), 2),
        "temperature_std_c": round(float(np.std(temperatures)), 2),
        "humidity_mean_pct": round(float(np.mean(humidity)), 2),
        "high_temperature_count": int(np.count_nonzero(temperatures >= 30.0)),
        "low_battery_count": int(
            np.count_nonzero(df["battery_pct"].to_numpy(dtype=float) < 20.0)
        ),
    }


def summarize_by_sensor(df: pd.DataFrame) -> pd.DataFrame:
    """Use Pandas groupby/aggregation to summarize readings by sensor."""
    if df.empty:
        return pd.DataFrame(
            columns=[
                "sensor_id",
                "reading_count",
                "avg_temperature_c",
                "avg_humidity_pct",
                "avg_battery_pct",
                "high_temperature_count",
            ]
        )

    grouped = df.groupby("sensor_id", as_index=False).agg(
        reading_count=("temperature_c", "size"),
        avg_temperature_c=("temperature_c", "mean"),
        avg_humidity_pct=("humidity_pct", "mean"),
        avg_battery_pct=("battery_pct", "mean"),
        high_temperature_count=("temperature_status", lambda values: int((values == "High").sum())),
    )
    numeric = ["avg_temperature_c", "avg_humidity_pct", "avg_battery_pct"]
    grouped[numeric] = grouped[numeric].round(2)
    return grouped.sort_values("sensor_id").reset_index(drop=True)


def find_alerts(df: pd.DataFrame) -> pd.DataFrame:
    """Return readings with high temperature or low battery."""
    mask = (df["temperature_c"] >= 30.0) | (df["battery_pct"] < 20.0)
    columns = [
        "timestamp",
        "sensor_id",
        "temperature_c",
        "humidity_pct",
        "battery_pct",
        "temperature_status",
        "low_battery",
    ]
    return df.loc[mask, columns].copy().reset_index(drop=True)


def run_analysis(csv_path: str | Path, output_dir: str | Path) -> dict[str, Any]:
    """Run the complete analysis and write CSV/JSON outputs."""
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    cleaned = load_and_clean_data(csv_path)
    metrics = calculate_numpy_metrics(cleaned)
    sensor_summary = summarize_by_sensor(cleaned)
    alerts = find_alerts(cleaned)

    cleaned.to_csv(out / "cleaned_readings.csv", index=False)
    sensor_summary.to_csv(out / "sensor_summary.csv", index=False)
    alerts.to_csv(out / "alerts.csv", index=False)
    with (out / "overall_metrics.json").open("w", encoding="utf-8") as file:
        json.dump(metrics, file, indent=2)

    return {
        "metrics": metrics,
        "sensor_summary": sensor_summary,
        "alerts": alerts,
        "output_dir": str(out.resolve()),
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Analyze synthetic IoT sensor readings using NumPy and Pandas."
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=Path(__file__).resolve().with_name("iot_sensor_readings.csv"),
        help="Input sensor CSV (default: included synthetic sample).",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path(__file__).parent / "output",
        help="Folder for generated CSV and JSON reports.",
    )
    args = parser.parse_args()

    try:
        result = run_analysis(args.input, args.output_dir)
    except (OSError, ValueError, pd.errors.ParserError) as exc:
        parser.error(str(exc))
    print("\nOVERALL METRICS")
    for key, value in result["metrics"].items():
        print(f"{key}: {value}")
    print("\nSENSOR SUMMARY")
    print(result["sensor_summary"].to_string(index=False))
    print(f"\nAlerts identified: {len(result['alerts'])}")
    print(f"Output files saved to: {result['output_dir']}")


if __name__ == "__main__":
    main()
