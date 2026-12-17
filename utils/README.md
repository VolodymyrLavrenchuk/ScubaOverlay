# Shearwater Dive Chart Generator (`make_chart.py`)

Generates a static Full HD (1920×1080) dive profile chart from a **Shearwater Cloud** CSV export for use as a video intro or transparent overlay in video editors.

## Features
* Renders the depth profile curve with gradient fill, an optional vertical **Max Depth** reference line (enabled by default), and a summary header (max depth, dive duration, min NDL, breathing gas, and water temperature).
* Optional **NDL** curve and right axis with a configurable threshold line (can be disabled for Nitrox dives).
* Optional muted background curve for **Water Temp**.
* Supports dark background or transparent export (`--transparent`).
* Customizable colors, line widths, thresholds, and font sizes via an external YAML config.

## Requirements
Requires **Python 3.10+**:
```bash
pip install pandas matplotlib pyyaml
```

## Usage

Basic run (looks for `chart_config.yaml` next to the script by default and saves the output to `dive_intro.png`):
```bash
python make_chart.py "path/to/dive.csv"
```

### Command-Line Arguments

| Argument | Description |
| :--- | :--- |
| `csv_file` | Path to the CSV file exported from Shearwater Cloud *(required)* |
| `-o`, `--output` | Output PNG file path (default: `dive_intro.png`) |
| `-c`, `--config` | Path to YAML configuration file (default: `chart_config.yaml` next to the script) |
| `--ndl-limit` | NDL threshold in minutes for the dashed warning line (overrides config; `0` to hide) |
| `--no-max-depth` | Hide the vertical max depth reference line and label |
| `--no-ndl` | Hide the NDL curve and right axis (useful for Nitrox dives) |
| `--no-temp` | Hide the water temperature curve and axis |
| `--transparent` | Render with a transparent background for overlaying on video |

### Examples
```bash
# Air dive chart (with max depth line, NDL curve, 5-min threshold, and temperature)
python make_chart.py "dive_air.csv" -o intro_air.png

# Override the NDL threshold line to 10 minutes
python make_chart.py "dive_air.csv" --ndl-limit 10 -o intro_air_10m.png

# Nitrox dive chart (without NDL curve or max depth line)
python make_chart.py "dive_ean32.csv" --no-ndl --no-max-depth -o intro_nitrox.png

# Transparent background without temperature curve
python make_chart.py "dive.csv" --transparent --no-temp -o overlay.png
```

## Configuration (`chart_config.yaml`)

The configuration file is required; if missing, the script raises a `FileNotFoundError`.
