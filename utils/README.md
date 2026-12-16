# Shearwater Dive Chart Generator (`make_chart.py`)

Generates a static Full HD (1920×1080) dive profile chart from a **Shearwater Cloud** CSV export for use as a video intro or transparent overlay in video editors.

## Features
* Renders the depth profile curve with gradient fill and a summary header (max depth, dive duration, min NDL, breathing gas, and water temperature).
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
| `--no-ndl` | Hide the NDL curve and right axis (useful for Nitrox dives) |
| `--no-temp` | Hide the water temperature curve and axis |
| `--transparent` | Render with a transparent background for overlaying on video |

### Examples
```bash
# Air dive chart (with NDL curve, 5-min threshold, and temperature)
python make_chart.py "dive_air.csv" -o intro_air.png

# Override the NDL threshold line to 10 minutes
python make_chart.py "dive_air.csv" --ndl-limit 10 -o intro_air_10m.png

# Nitrox dive chart (without NDL curve)
python make_chart.py "dive_ean32.csv" --no-ndl -o intro_nitrox.png

# Transparent background without temperature curve
python make_chart.py "dive.csv" --transparent --no-temp -o overlay.png
```

## Configuration (`chart_config.yaml`)

The configuration file is required; if missing, the script raises a `FileNotFoundError`.

```yaml
thresholds:
  ndl_limit_mins: 5      # NDL threshold line in minutes (0 to disable)

figure:
  width_inches: 16       # Width in inches (16 * 120 dpi = 1920 px)
  height_inches: 9       # Height in inches (9 * 120 dpi = 1080 px)
  dpi: 120               # Pixel density
  alpha_bg_opacity: 0.35 # Plot area background opacity in --transparent mode

colors:
  fig_bg: "#12161f"      # Full image background color
  ax_bg: "#181e2a"       # Plot area background color
  ax_bg_alpha: "#0d1117" # Plot area background color when --transparent is enabled
  depth: "#00D4FF"       # Depth curve and axis color
  ndl: "#B8333A"         # NDL curve and axis color
  ndl_limit: "#B8333A"   # NDL threshold line color
  temp: "#5C7A6B"        # Muted water temperature curve and axis color
  text: "#E0E0E0"        # Time axis text color
  title: "#FFFFFF"       # Header title color
  grid: "#2c3545"        # Grid line color
  legend_edge: "#3a4559" # Legend border color

lines:
  depth_width: 3.5       # Depth line width
  depth_fill_alpha: 0.20 # Depth area fill opacity
  ndl_width: 3.0         # NDL line width
  ndl_limit_width: 1.5   # NDL threshold line width
  temp_width: 1.5        # Background temperature line width
  grid_width: 0.8        # Grid line width

fonts:
  title_size: 16         # Header title font size
  axis_label_size: 15    # Axis label font size
  tick_size: 13          # Axis tick font size
  legend_size: 13        # Legend font size
```
