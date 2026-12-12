"""Regenerate the presentation figures using the shared expression CSV."""

import csv
import math
from pathlib import Path

from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.font_manager import FontProperties
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from matplotlib.text import Text
from matplotlib.transforms import Bbox


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DONOR_STYLES = {"O1": ("#0072B2", "o"), "O2": ("#D55E00", "s"), "O3": ("#009E73", "^")}
NAVY = "#18212B"
SLATE = "#44515D"
POSTER_FONT_FAMILIES = ("Times New Roman", "Liberation Serif", "DejaVu Serif")
NANOG_LIMITS = (-5.25, 6.0)
NANOG_TICKS = (-4, -2, 0, 2, 4, 6)
PLOT_FIELDS = ("gene", "donor_id", "stage", "condition")


def read_expression(path):
    values = {}
    with path.open(encoding="utf-8", newline="") as source:
        reader = csv.DictReader(source)
        fields = {*PLOT_FIELDS, "expression_log2_rpm"}
        if not fields.issubset(reader.fieldnames or ()):
            raise ValueError(f"Expected prepared expression columns in {path}")
        for row in reader:
            key = tuple(row[field] for field in PLOT_FIELDS)
            if key in values:
                raise ValueError(f"Duplicate expression record: {key}")
            try:
                value = float(row["expression_log2_rpm"])
            except (TypeError, ValueError) as error:
                raise ValueError(f"Invalid expression value for {key}") from error
            if not math.isfinite(value):
                raise ValueError(f"Invalid expression value for {key}")
            values[key] = value
    return values


def make_panels(title, title_size, *, share_y=False, poster=False):
    figure = Figure(figsize=(16, 9), facecolor="white")
    FigureCanvasAgg(figure)
    panels = figure.subplots(ncols=2, sharey=share_y)
    figure.subplots_adjust(left=0.105, right=0.95, bottom=0.245, top=0.80, wspace=0.30)
    figure.suptitle(title, fontsize=title_size, fontweight="semibold", color=NAVY,
                    y=0.95 if poster else 0.925)
    handles = [
        Line2D([], [], color=color, marker=marker, markerfacecolor="white",
               markersize=9, markeredgewidth=1.8, linewidth=2.5, label=donor)
        for donor, (color, marker) in DONOR_STYLES.items()
    ]
    figure.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 0.104),
                  ncols=3, frameon=False, fontsize=17, columnspacing=2.25,
                  handlelength=2.4, labelcolor=NAVY)
    if not poster:
        figure.text(0.5, 0.052, "GSE165177, Experiment 2, 10-day exposure, 3 donors",
                    ha="center", va="center", fontsize=14, color=SLATE)
    return figure, panels


def style_panel(panel, title, x_labels, x_limits, y_limits, y_ticks, *, poster=False):
    axis_color = "black" if poster else "#9DA7B0"
    grid_color = "#BBCAD1" if poster else "#E3E7EB"
    panel.set_title(title, fontsize=23, fontweight="semibold", pad=16, color=NAVY)
    units = "log₂ RPM" if poster else r"log$_2$ RPM"
    panel.set_ylabel(f"Expression ({units})", fontsize=17, labelpad=12)
    panel.set_xticks(range(len(x_labels)), x_labels)
    panel.set_xlim(x_limits)
    panel.set_ylim(y_limits)
    panel.set_yticks(y_ticks)
    panel.tick_params(axis="both", labelleft=True, labelsize=16, length=4 if poster else 0,
                      width=1, pad=11, color=axis_color, labelcolor=NAVY)
    panel.grid(axis="y", color=grid_color, linewidth=.95 if poster else .9)
    panel.set_axisbelow(True)
    for edge in ("top", "right"):
        panel.spines[edge].set_visible(False)
    for edge in ("left", "bottom"):
        panel.spines[edge].set_color(axis_color)
        panel.spines[edge].set_linewidth(1.12 if poster else .85)


def draw_donor(panel, values, gene, donor, stage_conditions, y_limits):
    points = [values[gene, donor, stage, condition] for stage, condition in stage_conditions]
    low, high = y_limits
    if any(not low < value < high for value in points):
        raise ValueError(f"A {gene} point for {donor} falls outside the figure's y-axis range")
    positions = range(len(points))
    color, marker = DONOR_STYLES[donor]
    panel.plot(positions, points, color=color, alpha=0.90, linewidth=2.5, solid_capstyle="round")
    panel.scatter(positions, points, s=125, marker=marker, facecolors="none", edgecolors=color,
                  linewidths=2.05, zorder=4)


def style_poster_text(figure):
    font_family = FontProperties(family=POSTER_FONT_FAMILIES).get_name()
    for label in figure.findobj(Text):
        label.set_fontfamily(font_family)
        label.set_color("black")


def marker_figure(values, *, poster=False):
    title = "Gene expression before, during, and after reprogramming"
    figure, panels = make_panels(title, title_size=36 if poster else 30, poster=poster)
    stages = (("baseline", "untreated"), ("day_10", "reprogramming_arm"), ("recovery", "reprogramming_arm"))
    stage_labels = ("Baseline", "Day 10", "Recovery") if poster else ("Starting", "During", "Recovery")
    genes = (
        ("NANOG", "NANOG", NANOG_LIMITS, NANOG_TICKS),
        ("S100A4", "S100A4 (FSP1)", (7.80, 10.20), (8, 8.5, 9, 9.5, 10)),
    )
    for panel, (gene, label, limits, ticks) in zip(panels, genes, strict=True):
        for donor in DONOR_STYLES:
            draw_donor(panel, values, gene, donor, stages, limits)
        style_panel(panel, label, stage_labels, (-0.24, 2.24), limits, ticks, poster=poster)
    if poster:
        style_poster_text(figure)
    return figure


def control_figure(values, *, poster=False):
    title = (
        "The NANOG gap narrowed after recovery"
        if poster else "NANOG expression in reprogrammed and matched control samples"
    )
    figure, panels = make_panels(title, title_size=34 if poster else 27, share_y=True, poster=poster)
    stages = ("day_10", "recovery")
    labels = ("Day 10", "Recovery") if poster else ("During reprogramming", "After recovery")
    for panel, stage, label in zip(panels, stages, labels, strict=True):
        pair = ((stage, "mock_control"), (stage, "reprogramming_arm"))
        for donor in DONOR_STYLES:
            draw_donor(panel, values, "NANOG", donor, pair, NANOG_LIMITS)
        style_panel(panel, label, ("Mock-treated", "Reprogrammed"), (-0.25, 1.25),
                    NANOG_LIMITS, NANOG_TICKS, poster=poster)
    if poster:
        style_poster_text(figure)
    return figure


def s100a4_difference_figure(values):
    navy, cream, panel_color = "#033C5A", "#F6F1E8", "#FFFDF8"
    figure = Figure(figsize=(12, 6.2), facecolor=cream)
    FigureCanvasAgg(figure)
    figure.add_artist(Rectangle((0, 1 - 7 / 620), 1, 7 / 620,
                                transform=figure.transFigure, facecolor=navy, edgecolor="none"))
    figure.text(.5, .91, "S100A4 relative to matched mock controls", ha="center", va="center",
                fontsize=30, fontweight="bold")

    panel = figure.add_axes((.09, .265, .88, .50), facecolor=panel_color)
    panel.set_xlim(-1.25, 1.25)
    panel.set_ylim(-.52, 2.52)
    positions = (2, 1, 0)
    panel.set_yticks(positions, tuple(DONOR_STYLES))
    panel.set_xticks((-1, -.5, 0, .5, 1))
    panel.tick_params(axis="both", color="black",
                      labelsize=18, length=5, width=1.2, pad=7)
    panel.grid(axis="x", color="#BBCAD1", linewidth=1.15)
    panel.set_axisbelow(True)

    for donor, y in zip(DONOR_STYLES, positions, strict=True):
        day_10, recovery = (
            values["S100A4", donor, stage, "reprogramming_arm"]
            - values["S100A4", donor, stage, "mock_control"]
            for stage in ("day_10", "recovery")
        )
        if any(abs(value) >= 1.25 for value in (day_10, recovery)):
            raise ValueError(f"An S100A4 difference for {donor} falls outside the figure's x-axis range")
        color, _ = DONOR_STYLES[donor]
        panel.plot((recovery, day_10), (y, y), color="#A6B9C3", linewidth=1.6, zorder=2)
        panel.scatter(recovery, y, marker="o", facecolors=panel_color, edgecolors=color,
                      s=180, linewidth=2.6, zorder=4)
        panel.scatter(day_10, y, marker="o", facecolors=color, edgecolors=color,
                      s=180, linewidth=1.3, zorder=4)

    for name, spine in panel.spines.items():
        spine.set_visible(name in ("left", "bottom"))
        spine.set_color("black")
        spine.set_linewidth(1.35)
    panel.set_xlabel("Expression difference from matched mock (log₂ RPM)", labelpad=9, fontsize=18)
    for x, wording in ((.23, "Lower than mock"), (.77, "Higher than mock")):
        panel.text(x, 1.105, wording, ha="center", va="bottom", transform=panel.transAxes,
                   fontsize=16, fontweight="bold")
    handles = [
        Line2D([], [], linestyle="", marker="o", color="black", markerfacecolor=fill,
               markeredgewidth=edge, label=label, markersize=11)
        for label, fill, edge in (("Day 10", "black", 1), ("Recovery", panel_color, 2))
    ]
    figure.legend(handles=handles, loc="lower center", ncols=2, bbox_to_anchor=(.53, .008),
                  frameon=False, fontsize=22, columnspacing=2)
    style_poster_text(figure)
    return figure


def save_poster_figure(figure, path):
    # Leave room below the donor key for the separate legend on the poster.
    figure.canvas.draw()
    renderer = figure.canvas.get_renderer()
    key_bounds = figure.legends[0].get_window_extent(renderer)
    key_in_inches = key_bounds.transformed(figure.dpi_scale_trans.inverted())
    width, height = figure.get_size_inches()
    bounds = Bbox.from_extents(0, key_in_inches.y0 - 0.15, width, height)
    figure.savefig(path, dpi=160, facecolor="white", bbox_inches=bounds)


def main():
    values = read_expression(PROJECT_ROOT / "results" / "expression.csv")
    figures = (
        ("marker-expression-10-day.png", marker_figure(values)),
        ("nanog-matched-controls.png", control_figure(values)),
    )
    destination = PROJECT_ROOT / "results" / "figures"
    destination.mkdir(parents=True, exist_ok=True)
    for filename, figure in figures:
        figure.savefig(destination / filename, dpi=160, facecolor="white")
        print(f"Wrote results/figures/{filename}")

    poster_figures = (marker_figure(values, poster=True), control_figure(values, poster=True))
    for number, figure in enumerate(poster_figures, start=1):
        filename = f"figure-{number}-poster.png"
        save_poster_figure(figure, destination / filename)
        print(f"Wrote results/figures/{filename}")

    s100a4_difference_figure(values).savefig(destination / "figure-3-poster.png", dpi=200)
    print("Wrote results/figures/figure-3-poster.png")


if __name__ == "__main__":
    try:
        main()
    except KeyError as error:
        raise SystemExit(f"Plotting failed. Missing gene/donor/stage/condition record: {error}") from error
    except (OSError, ValueError, csv.Error) as error:
        raise SystemExit(f"Plotting failed: {error}") from error
