# Week 3 Python Practical: NumPy and Pandas

## Purpose
This practical reinforces the Week 3 LMS topics: Introduction to NumPy, NumPy Operations, and Introduction to Pandas and Operations.

The example analyzes a small **synthetic** IoT sensor dataset. It is a learning example only; it is not real UCT data, customer data, or readings from deployed devices.

## Files

- `sensor_analysis.py` - reusable data-loading, cleaning, NumPy metrics, Pandas grouping, alert filtering, and output functions.
- `data/iot_sensor_readings.csv` - sample readings with a few missing numeric values for cleaning practice.
- `tests/test_sensor_analysis.py` - automated tests.
- `requirements.txt` - required Python libraries.

## Setup

Python 3.10 or later is recommended.

```bash
python -m venv .venv
```

Windows:

```powershell
.venv\Scripts\activate
```

macOS/Linux:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Run the practical

From this folder:

```bash
python sensor_analysis.py
```

The script creates an `output` folder containing:

- `cleaned_readings.csv`
- `sensor_summary.csv`
- `alerts.csv`
- `overall_metrics.json`

To use a different CSV:

```bash
python sensor_analysis.py --input path/to/readings.csv --output-dir my_output
```

The input CSV must contain `timestamp`, `sensor_id`, `temperature_c`, `humidity_pct`, and `battery_pct` columns.

## Run tests

```bash
python -m unittest discover -s tests -v
```

## Concepts demonstrated

### NumPy

- Convert Pandas columns to NumPy arrays with `to_numpy()`.
- Calculate mean, minimum, maximum, and standard deviation.
- Use boolean conditions and `np.count_nonzero()`.
- Apply vectorized arithmetic to convert Celsius to Fahrenheit.
- Use `np.where()` to create condition-based labels.

### Pandas

- Read CSV data into a DataFrame.
- Parse dates and convert columns to numeric types.
- Identify and handle missing values.
- Create derived columns.
- Filter rows using Boolean masks.
- Group records with `groupby()` and calculate aggregations.
- Export cleaned data and summaries to CSV.

## Suggested hands-on changes

1. Change the high-temperature threshold from 30 C to 28 C and compare alert counts.
2. Add a `reading_date` column using the timestamp.
3. Group the readings by sensor and date.
4. Calculate the median temperature for each sensor.
5. Add another sensor to the CSV and confirm that it appears in the summary.

## Data-handling note

Missing numeric values are filled with the median of the respective column after invalid timestamps and sensor IDs are removed. This is a transparent teaching choice for the small sample. A real production workflow would require a domain-approved missing-data policy and validated source data.
