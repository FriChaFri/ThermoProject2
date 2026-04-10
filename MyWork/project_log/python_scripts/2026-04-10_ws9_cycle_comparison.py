#!/usr/bin/env python3
"""
Baseline ideal-cycle comparison for Project C.

This script creates the first real computational artifact for the Project 2
thermodynamic cycle-comparison topic. It intentionally stays at the level of a
clear baseline screening model rather than a fully validated propulsion design.

Outputs written to MyWork/deliverables/:
- 2026-04-10_WS9-cycle-comparison-results.csv
- 2026-04-10_WS9-cycle-comparison-results.json
- 2026-04-10_WS9-cycle-comparison-summary.png
- 2026-04-10_WS9-cycle-comparison-summary.svg
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import PercentFormatter


REPO_ROOT = Path(__file__).resolve().parents[3]
DELIVERABLES_DIR = REPO_ROOT / "MyWork" / "deliverables"

AIR_STANDARD = {
    "T1_K": 300.0,
    "p1_kPa": 101.325,
    "gamma": 1.4,
    "cp_kJ_per_kgK": 1.004,
    "cv_kJ_per_kgK": 0.718,
}

BASELINE_ASSUMPTIONS = {
    "Otto": {
        "compression_ratio": 10.0,
        "heat_added_kJ_per_kg": 650.0,
    },
    "Diesel": {
        "compression_ratio": 18.0,
        "cutoff_ratio": 2.0,
    },
    "Brayton": {
        "pressure_ratio": 8.0,
        "turbine_inlet_temperature_K": 1400.0,
    },
    "Rankine": {
        "boiler_pressure_MPa": 8.0,
        "condenser_pressure_kPa": 10.0,
        "turbine_inlet_temperature_K": 773.15,
        "h1_kJ_per_kg": 191.8,
        "vf_m3_per_kg": 0.00101,
        "h3_kJ_per_kg": 3375.0,
        "s3_kJ_per_kgK": 6.60,
        "sf_kJ_per_kgK": 0.476,
        "sfg_kJ_per_kgK": 7.67,
        "h_fg_kJ_per_kg": 2392.0,
    },
}

PRACTICAL_FIT = {
    "Otto": {
        "score": 0.75,
        "summary": (
            "Strong power density and simpler packaging than a closed steam cycle, "
            "but moderate efficiency limits endurance."
        ),
    },
    "Diesel": {
        "score": 0.65,
        "summary": (
            "High thermal efficiency supports endurance, though compression-ignition "
            "hardware and fuel-system mass are still penalties."
        ),
    },
    "Brayton": {
        "score": 0.85,
        "summary": (
            "Continuous-flow architecture and aircraft heritage are attractive, but "
            "simple-cycle efficiency can be weak at small drone scale."
        ),
    },
    "Rankine": {
        "score": 0.20,
        "summary": (
            "The boiler, condenser, and working-fluid loop make this the least "
            "practical fit for a cargo drone despite respectable idealized work output."
        ),
    },
}

PLOT_COLORS = {
    "Otto": "#C8553D",
    "Diesel": "#4C6A92",
    "Brayton": "#4F8A5B",
    "Rankine": "#B78846",
}

WORK_SCORE_CAP_KJ_PER_KG = 700.0


def evaluate_otto() -> dict[str, float | str]:
    gamma = AIR_STANDARD["gamma"]
    cv = AIR_STANDARD["cv_kJ_per_kgK"]
    t1 = AIR_STANDARD["T1_K"]
    r = BASELINE_ASSUMPTIONS["Otto"]["compression_ratio"]
    q_in = BASELINE_ASSUMPTIONS["Otto"]["heat_added_kJ_per_kg"]

    t2 = t1 * r ** (gamma - 1.0)
    t3 = t2 + q_in / cv
    t4 = t3 / r ** (gamma - 1.0)
    q_out = cv * (t4 - t1)
    w_net = q_in - q_out
    eta = w_net / q_in

    return {
        "cycle": "Otto",
        "thermal_efficiency": eta,
        "net_specific_work_kJ_per_kg": w_net,
        "heat_added_kJ_per_kg": q_in,
        "state_summary": (
            f"T2={t2:.1f} K, T3={t3:.1f} K, T4={t4:.1f} K under r={r:.1f}"
        ),
    }


def evaluate_diesel() -> dict[str, float | str]:
    gamma = AIR_STANDARD["gamma"]
    cp = AIR_STANDARD["cp_kJ_per_kgK"]
    cv = AIR_STANDARD["cv_kJ_per_kgK"]
    t1 = AIR_STANDARD["T1_K"]
    r = BASELINE_ASSUMPTIONS["Diesel"]["compression_ratio"]
    cutoff = BASELINE_ASSUMPTIONS["Diesel"]["cutoff_ratio"]

    t2 = t1 * r ** (gamma - 1.0)
    t3 = t2 * cutoff
    t4 = t3 * (cutoff / r) ** (gamma - 1.0)
    q_in = cp * (t3 - t2)
    q_out = cv * (t4 - t1)
    w_net = q_in - q_out
    eta = w_net / q_in

    return {
        "cycle": "Diesel",
        "thermal_efficiency": eta,
        "net_specific_work_kJ_per_kg": w_net,
        "heat_added_kJ_per_kg": q_in,
        "state_summary": (
            f"T2={t2:.1f} K, T3={t3:.1f} K, T4={t4:.1f} K under r={r:.1f}, rc={cutoff:.1f}"
        ),
    }


def evaluate_brayton() -> dict[str, float | str]:
    gamma = AIR_STANDARD["gamma"]
    cp = AIR_STANDARD["cp_kJ_per_kgK"]
    t1 = AIR_STANDARD["T1_K"]
    pressure_ratio = BASELINE_ASSUMPTIONS["Brayton"]["pressure_ratio"]
    t3 = BASELINE_ASSUMPTIONS["Brayton"]["turbine_inlet_temperature_K"]
    exponent = (gamma - 1.0) / gamma

    t2 = t1 * pressure_ratio ** exponent
    t4 = t3 / pressure_ratio ** exponent
    q_in = cp * (t3 - t2)
    q_out = cp * (t4 - t1)
    w_net = q_in - q_out
    eta = w_net / q_in

    return {
        "cycle": "Brayton",
        "thermal_efficiency": eta,
        "net_specific_work_kJ_per_kg": w_net,
        "heat_added_kJ_per_kg": q_in,
        "state_summary": (
            f"T2={t2:.1f} K, T3={t3:.1f} K, T4={t4:.1f} K under rp={pressure_ratio:.1f}"
        ),
    }


def evaluate_rankine() -> dict[str, float | str]:
    data = BASELINE_ASSUMPTIONS["Rankine"]
    h1 = data["h1_kJ_per_kg"]
    vf = data["vf_m3_per_kg"]
    p_low = data["condenser_pressure_kPa"]
    p_high = data["boiler_pressure_MPa"] * 1000.0
    h3 = data["h3_kJ_per_kg"]
    s3 = data["s3_kJ_per_kgK"]
    sf = data["sf_kJ_per_kgK"]
    sfg = data["sfg_kJ_per_kgK"]
    h_fg = data["h_fg_kJ_per_kg"]

    pump_work = vf * (p_high - p_low)
    h2 = h1 + pump_work
    quality = max(0.0, min(1.0, (s3 - sf) / sfg))
    h4 = h1 + quality * h_fg
    turbine_work = h3 - h4
    q_in = h3 - h2
    w_net = turbine_work - pump_work
    eta = w_net / q_in

    return {
        "cycle": "Rankine",
        "thermal_efficiency": eta,
        "net_specific_work_kJ_per_kg": w_net,
        "heat_added_kJ_per_kg": q_in,
        "state_summary": (
            "Simplified steam-table anchor points with "
            f"x4={quality:.3f}, h2={h2:.1f}, h4={h4:.1f} kJ/kg"
        ),
    }


def build_results_table() -> pd.DataFrame:
    rows = [
        evaluate_otto(),
        evaluate_diesel(),
        evaluate_brayton(),
        evaluate_rankine(),
    ]
    df = pd.DataFrame(rows)
    df["practical_fit_score"] = df["cycle"].map(
        {name: payload["score"] for name, payload in PRACTICAL_FIT.items()}
    )
    df["practical_summary"] = df["cycle"].map(
        {name: payload["summary"] for name, payload in PRACTICAL_FIT.items()}
    )

    best_eta = df["thermal_efficiency"].max()
    df["efficiency_score"] = df["thermal_efficiency"] / best_eta
    df["work_score"] = (
        df["net_specific_work_kJ_per_kg"].clip(upper=WORK_SCORE_CAP_KJ_PER_KG)
        / WORK_SCORE_CAP_KJ_PER_KG
    )
    df["recommendation_score"] = (
        0.45 * df["efficiency_score"]
        + 0.25 * df["work_score"]
        + 0.30 * df["practical_fit_score"]
    )
    df["thermal_efficiency_pct"] = 100.0 * df["thermal_efficiency"]
    df["recommended"] = False
    df.loc[df["recommendation_score"].idxmax(), "recommended"] = True
    return df.sort_values("recommendation_score", ascending=False).reset_index(drop=True)


def create_summary_figure(df: pd.DataFrame) -> tuple[Path, Path]:
    ordered = df.copy()
    ordered["cycle"] = pd.Categorical(
        ordered["cycle"],
        categories=["Otto", "Diesel", "Brayton", "Rankine"],
        ordered=True,
    )
    ordered = ordered.sort_values("cycle")
    colors = [PLOT_COLORS[name] for name in ordered["cycle"]]

    plt.style.use("seaborn-v0_8-whitegrid")
    fig, axes = plt.subplots(1, 2, figsize=(12, 5.8))
    fig.patch.set_facecolor("#FCFBF7")

    eff_ax, work_ax = axes
    eff_ax.bar(ordered["cycle"], ordered["thermal_efficiency"], color=colors, width=0.65)
    eff_ax.set_title("Thermal Efficiency")
    eff_ax.set_ylabel("Efficiency")
    eff_ax.yaxis.set_major_formatter(PercentFormatter(1.0))
    eff_ax.set_ylim(0.0, max(ordered["thermal_efficiency"]) * 1.20)

    work_ax.bar(
        ordered["cycle"],
        ordered["net_specific_work_kJ_per_kg"],
        color=colors,
        width=0.65,
    )
    work_ax.set_title("Net Specific Work")
    work_ax.set_ylabel("kJ/kg")
    work_ax.set_ylim(0.0, max(ordered["net_specific_work_kJ_per_kg"]) * 1.20)

    for ax, field, fmt in (
        (eff_ax, "thermal_efficiency", "{:.1%}"),
        (work_ax, "net_specific_work_kJ_per_kg", "{:.0f}"),
    ):
        for patch, value in zip(ax.patches, ordered[field], strict=True):
            ax.annotate(
                fmt.format(value),
                (patch.get_x() + patch.get_width() / 2.0, patch.get_height()),
                ha="center",
                va="bottom",
                xytext=(0, 5),
                textcoords="offset points",
                fontsize=10,
                color="#1F2933",
            )

    recommendation = df.loc[df["recommended"]].iloc[0]
    fig.suptitle(
        "Project C Baseline Ideal-Cycle Comparison for a Cargo/Delivery Drone",
        fontsize=14,
        y=1.02,
    )
    fig.text(
        0.5,
        0.02,
        (
            f"Recommendation: {recommendation['cycle']} | "
            "Score blends thermal efficiency, capped specific work, and practical-fit notes. "
            "Rankine uses simplified steam-property anchor values rather than a full property library."
        ),
        ha="center",
        fontsize=9.5,
        color="#374151",
    )
    fig.tight_layout(rect=(0.02, 0.08, 1.0, 0.95))

    png_path = DELIVERABLES_DIR / "2026-04-10_WS9-cycle-comparison-summary.png"
    svg_path = DELIVERABLES_DIR / "2026-04-10_WS9-cycle-comparison-summary.svg"
    fig.savefig(png_path, dpi=220, bbox_inches="tight")
    fig.savefig(svg_path, bbox_inches="tight")
    plt.close(fig)
    return png_path, svg_path


def save_results(df: pd.DataFrame) -> tuple[Path, Path]:
    csv_path = DELIVERABLES_DIR / "2026-04-10_WS9-cycle-comparison-results.csv"
    json_path = DELIVERABLES_DIR / "2026-04-10_WS9-cycle-comparison-results.json"

    export_df = df.copy()
    export_df["thermal_efficiency"] = export_df["thermal_efficiency"].round(6)
    export_df["thermal_efficiency_pct"] = export_df["thermal_efficiency_pct"].round(2)
    export_df["net_specific_work_kJ_per_kg"] = export_df["net_specific_work_kJ_per_kg"].round(2)
    export_df["heat_added_kJ_per_kg"] = export_df["heat_added_kJ_per_kg"].round(2)
    export_df["recommendation_score"] = export_df["recommendation_score"].round(4)
    export_df.to_csv(csv_path, index=False)

    payload = {
        "project": "Project C thermodynamic cycle comparison",
        "application": "Cargo/delivery drone",
        "assumptions": {
            "air_standard": AIR_STANDARD,
            "cycle_specific": BASELINE_ASSUMPTIONS,
            "practical_fit_notes": PRACTICAL_FIT,
            "score_method": (
                "0.45 * normalized efficiency + 0.25 * capped specific-work score "
                "+ 0.30 * practical-fit score"
            ),
            "specific_work_cap_kJ_per_kg": WORK_SCORE_CAP_KJ_PER_KG,
            "rankine_note": (
                "Rankine state properties are anchored to a simplified set of steam-table "
                "values for a baseline screening model."
            ),
        },
        "results": export_df.to_dict(orient="records"),
    }
    json_path.write_text(json.dumps(payload, indent=2))
    return csv_path, json_path


def print_summary(df: pd.DataFrame) -> None:
    display = df[
        [
            "cycle",
            "thermal_efficiency_pct",
            "net_specific_work_kJ_per_kg",
            "heat_added_kJ_per_kg",
            "recommendation_score",
        ]
    ].copy()
    display = display.rename(
        columns={
            "cycle": "Cycle",
            "thermal_efficiency_pct": "Efficiency (%)",
            "net_specific_work_kJ_per_kg": "Net Work (kJ/kg)",
            "heat_added_kJ_per_kg": "Heat Added (kJ/kg)",
            "recommendation_score": "WS9 Score",
        }
    )
    print("\nBaseline Project C cycle-comparison results\n")
    print(
        display.to_string(
            index=False,
            formatters={
                "Efficiency (%)": "{:.2f}".format,
                "Net Work (kJ/kg)": "{:.2f}".format,
                "Heat Added (kJ/kg)": "{:.2f}".format,
                "WS9 Score": "{:.3f}".format,
            },
        )
    )

    winner = df.loc[df["recommended"]].iloc[0]
    print("\nRecommendation")
    print(f"- Selected cycle: {winner['cycle']}")
    print(f"- Why: {winner['practical_summary']}")
    print(f"- State summary: {winner['state_summary']}")


def main() -> int:
    DELIVERABLES_DIR.mkdir(parents=True, exist_ok=True)
    results = build_results_table()
    csv_path, json_path = save_results(results)
    png_path, svg_path = create_summary_figure(results)
    print_summary(results)
    print("\nFiles written")
    print(f"- {csv_path.relative_to(REPO_ROOT)}")
    print(f"- {json_path.relative_to(REPO_ROOT)}")
    print(f"- {png_path.relative_to(REPO_ROOT)}")
    print(f"- {svg_path.relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
