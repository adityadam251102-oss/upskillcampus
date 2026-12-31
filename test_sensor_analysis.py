import sys
import tempfile
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
PRACTICAL = BASE / "learning_practicals" / "week03_numpy_pandas"
sys.path.insert(0, str(PRACTICAL))

from sensor_analysis import (
    calculate_numpy_metrics,
    find_alerts,
    load_and_clean_data,
    run_analysis,
    summarize_by_sensor,
)

SAMPLE = PRACTICAL / "data" / "iot_sensor_readings.csv"


class SensorAnalysisTests(unittest.TestCase):
    def setUp(self):
        self.df = load_and_clean_data(SAMPLE)

    def test_missing_numeric_values_are_imputed(self):
        self.assertEqual(len(self.df), 12)
        self.assertFalse(self.df[["temperature_c", "humidity_pct", "battery_pct"]].isna().any().any())

    def test_numpy_metrics_are_calculated(self):
        metrics = calculate_numpy_metrics(self.df)
        self.assertEqual(metrics["record_count"], 12)
        self.assertEqual(metrics["high_temperature_count"], 3)
        self.assertGreater(metrics["temperature_mean_c"], 0)

    def test_sensor_groupby_has_three_sensors(self):
        summary = summarize_by_sensor(self.df)
        self.assertEqual(summary["sensor_id"].tolist(), ["S-101", "S-102", "S-103"])
        self.assertEqual(int(summary["reading_count"].sum()), 12)

    def test_alerts_flag_high_temperature_or_low_battery(self):
        alerts = find_alerts(self.df)
        self.assertGreaterEqual(len(alerts), 4)
        self.assertTrue(
            ((alerts["temperature_c"] >= 30) | (alerts["battery_pct"] < 20)).all()
        )

    def test_end_to_end_writes_all_outputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = run_analysis(SAMPLE, tmp)
            for filename in [
                "cleaned_readings.csv",
                "sensor_summary.csv",
                "alerts.csv",
                "overall_metrics.json",
            ]:
                self.assertTrue((Path(tmp) / filename).is_file(), filename)
            self.assertEqual(result["metrics"]["record_count"], 12)


if __name__ == "__main__":
    unittest.main(verbosity=2)
