import argparse
from dataclasses import dataclass
from pathlib import Path
from typing import Any
import matplotlib.pyplot as plt
import pandas as pd
import yaml


@dataclass
class DiveData:
    time_mins: pd.Series
    depth: pd.Series
    ndl: pd.Series
    temp: pd.Series
    gas_label: str


def load_config(config_path: str) -> dict[str, Any]:
    path = Path(config_path)
    if not path.is_file():
        raise FileNotFoundError(f"Configuration file not found: {path.resolve()}")
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def load_dive_data(csv_path: str) -> DiveData:
    df = pd.read_csv(csv_path, skiprows=2)
    time_mins = pd.to_numeric(df["Time (sec)"], errors="coerce").fillna(0) / 60.0
    depth = pd.to_numeric(df["Depth"], errors="coerce").fillna(0)
    ndl = pd.to_numeric(df["Current NDL"], errors="coerce").clip(upper=99)
    temp = pd.to_numeric(df["Water Temp"], errors="coerce").ffill().bfill()

    o2_pct = int(round(float(df["Fraction O2"].iloc[0]) * 100))
    gas_label = "Air" if o2_pct == 21 else f"EAN{o2_pct}"

    return DiveData(time_mins, depth, ndl, temp, gas_label)


def style_y_axis(ax: plt.Axes, ylabel: str, color: str, fonts: dict[str, Any]) -> None:
    ax.set_ylabel(ylabel, color=color, fontsize=fonts["axis_label_size"], fontweight="bold")
    ax.tick_params(axis="y", labelcolor=color, labelsize=fonts["tick_size"])


def setup_figure(transparent: bool, cfg: dict[str, Any]) -> tuple[plt.Figure, plt.Axes]:
    fig_cfg, colors, lines, fonts = cfg["figure"], cfg["colors"], cfg["lines"], cfg["fonts"]
    plt.style.use("dark_background")
    fig, ax = plt.subplots(
        figsize=(fig_cfg["width_inches"], fig_cfg["height_inches"]), dpi=fig_cfg["dpi"]
    )

    if transparent:
        fig.patch.set_alpha(0.0)
        ax.patch.set_alpha(fig_cfg["alpha_bg_opacity"])
        ax.set_facecolor(colors["ax_bg_alpha"])
    else:
        fig.patch.set_facecolor(colors["fig_bg"])
        ax.set_facecolor(colors["ax_bg"])

    ax.set_xlabel("Dive Time (min)", color=colors["text"], fontsize=fonts["axis_label_size"])
    ax.tick_params(axis="x", labelcolor=colors["text"], labelsize=fonts["tick_size"])
    ax.grid(True, color=colors["grid"], linestyle="--", linewidth=lines["grid_width"], zorder=1)
    return fig, ax


def plot_depth(ax: plt.Axes, data: DiveData, cfg: dict[str, Any]) -> plt.Line2D:
    color = cfg["colors"]["depth"]
    lines_cfg = cfg["lines"]
    (line,) = ax.plot(
        data.time_mins,
        data.depth,
        color=color,
        linewidth=lines_cfg["depth_width"],
        label="Depth (m)",
        zorder=3,
    )
    ax.fill_between(
        data.time_mins, data.depth, 0, color=color, alpha=lines_cfg["depth_fill_alpha"], zorder=2
    )
    ax.set_ylim(data.depth.max() * 1.15, 0)
    ax.set_xlim(0, data.time_mins.max())
    style_y_axis(ax, "Depth (m)", color, cfg["fonts"])
    return line


def plot_ndl(
    ax_base: plt.Axes, data: DiveData, cfg: dict[str, Any], limit_mins: float
) -> plt.Line2D:
    color = cfg["colors"]["ndl"]
    limit_color = cfg["colors"]["ndl_limit"]
    ax_ndl = ax_base.twinx()

    (line,) = ax_ndl.plot(
        data.time_mins,
        data.ndl,
        color=color,
        linewidth=cfg["lines"]["ndl_width"],
        label="NDL (min)",
        zorder=4,
    )

    if limit_mins > 0:
        ax_ndl.axhline(
            y=limit_mins,
            color=limit_color,
            linestyle="--",
            linewidth=cfg["lines"]["ndl_limit_width"],
            alpha=0.75,
            zorder=3,
        )
        limit_str = f"{limit_mins:g}"
        ax_ndl.text(
            x=data.time_mins.max() * 0.01,
            y=limit_mins + 1.5,
            s=f"NDL {limit_str} min",
            color=limit_color,
            fontsize=cfg["fonts"]["tick_size"] - 2,
            alpha=0.85,
            zorder=4,
        )

    ax_ndl.set_ylim(0, 108)
    style_y_axis(ax_ndl, "NDL (min)", color, cfg["fonts"])
    return line


def plot_temp(
    ax_base: plt.Axes, data: DiveData, cfg: dict[str, Any], offset_right: bool
) -> plt.Line2D:
    color = cfg["colors"]["temp"]
    ax_temp = ax_base.twinx()

    if offset_right:
        ax_temp.spines["right"].set_position(("axes", 1.07))

    (line,) = ax_temp.plot(
        data.time_mins,
        data.temp,
        color=color,
        linewidth=cfg["lines"]["temp_width"],
        linestyle="-",
        alpha=0.55,
        label="Temp (°C)",
        zorder=2,
    )
    t_min, t_max = data.temp.min(), data.temp.max()
    margin = max(2.0, (t_max - t_min) * 0.5)
    ax_temp.set_ylim(t_min - margin, t_max + margin)
    style_y_axis(ax_temp, "Temp (°C)", color, cfg["fonts"])
    return line


def build_title(data: DiveData, show_ndl: bool) -> str:
    parts = [
        f"Max Depth: {data.depth.max():.1f} m",
        f"Time: {int(data.time_mins.max())} min",
    ]
    if show_ndl:
        valid_ndl = data.ndl[data.ndl > 0]
        min_ndl = int(valid_ndl.min()) if not valid_ndl.empty else 0
        parts.append(f"Min NDL: {min_ndl} min")

    t_min, t_max = int(round(data.temp.min())), int(round(data.temp.max()))
    temp_str = f"{t_min}°C" if t_min == t_max else f"{t_min}–{t_max}°C"
    parts.extend([f"Gas: {data.gas_label}", f"Water: {temp_str}"])
    return "  |  ".join(parts)


def generate_shearwater_chart(
    csv_path: str,
    output_png: str,
    config_path: str,
    transparent: bool = False,
    show_ndl: bool = True,
    show_temp: bool = True,
    ndl_limit_override: float | None = None,
) -> None:
    cfg = load_config(config_path)
    data = load_dive_data(csv_path)
    fig, ax1 = setup_figure(transparent, cfg)

    limit_mins = (
        ndl_limit_override
        if ndl_limit_override is not None
        else float(cfg["thresholds"]["ndl_limit_mins"])
    )

    lines = [plot_depth(ax1, data, cfg)]
    if show_ndl:
        lines.append(plot_ndl(ax1, data, cfg, limit_mins=limit_mins))
    if show_temp:
        lines.append(plot_temp(ax1, data, cfg, offset_right=show_ndl))

    plt.title(
        build_title(data, show_ndl),
        fontsize=cfg["fonts"]["title_size"],
        fontweight="bold",
        color=cfg["colors"]["title"],
        pad=18,
    )

    if len(lines) > 1:
        ax1.legend(
            lines,
            [line.get_label() for line in lines],
            loc="lower right",
            facecolor=cfg["colors"]["fig_bg"],
            edgecolor=cfg["colors"]["legend_edge"],
            fontsize=cfg["fonts"]["legend_size"],
        )

    plt.tight_layout()
    plt.savefig(output_png, dpi=cfg["figure"]["dpi"], transparent=transparent)
    plt.close(fig)
    print(f"Done: {output_png}")


def parse_args() -> argparse.Namespace:
    default_cfg = str(Path(__file__).with_name("chart_config.yaml"))
    parser = argparse.ArgumentParser(description="Generate a dive profile chart from a Shearwater CSV")
    parser.add_argument("csv_file", help="Path to the Shearwater CSV file")
    parser.add_argument("-o", "--output", default="dive_intro.png", help="Output PNG path")
    parser.add_argument("-c", "--config", default=default_cfg, help="Path to YAML config file")
    parser.add_argument("--transparent", action="store_true", help="Enable transparent background")
    parser.add_argument("--no-ndl", action="store_true", help="Hide NDL curve and axis")
    parser.add_argument("--no-temp", action="store_true", help="Hide temperature curve and axis")
    parser.add_argument(
        "--ndl-limit",
        type=float,
        default=None,
        help="NDL warning threshold in minutes (overrides config; 0 to hide)",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    generate_shearwater_chart(
        csv_path=args.csv_file,
        output_png=args.output,
        config_path=args.config,
        transparent=args.transparent,
        show_ndl=not args.no_ndl,
        show_temp=not args.no_temp,
        ndl_limit_override=args.ndl_limit,
    )
