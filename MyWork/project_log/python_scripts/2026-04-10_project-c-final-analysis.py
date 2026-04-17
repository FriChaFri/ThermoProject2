#!/usr/bin/env python3
"""
Final Project C analysis package for the cargo/delivery drone cycle comparison.

This script preserves the earlier WS9 baseline artifact while creating a stronger
final-project package with:

- baseline comparison tables
- practical screening tables
- optimization/sensitivity sweep summaries
- report-ready figures
- a machine-readable JSON summary

Outputs are written to:
MyWork/deliverables/final_project_c/
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from CoolProp.CoolProp import PropsSI
from matplotlib.gridspec import GridSpec
from matplotlib.ticker import PercentFormatter


REPO_ROOT = Path(__file__).resolve().parents[3]
PACKAGE_DIR = REPO_ROOT / "MyWork" / "deliverables" / "final_project_c"
FIGURES_DIR = PACKAGE_DIR / "figures"
TABLES_DIR = PACKAGE_DIR / "tables"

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
    },
}

SWEEP_RANGES = {
    "Otto": np.linspace(6.0, 16.0, 60),
    "Diesel": np.linspace(12.0, 24.0, 60),
    "Brayton": np.linspace(4.0, 18.0, 60),
    "Rankine": np.linspace(4.0, 16.0, 60),
}

MISSION_PROXY = {
    "shaft_power_requirement_kW": 25.0,
    "onboard_fuel_mass_kg": 15.0,
    "fuel_lower_heating_value_MJ_per_kg": 43.0,
    "cruise_speed_m_per_s": 22.0,
}

PLOT_COLORS = {
    "Otto": "#C8553D",
    "Diesel": "#4C6A92",
    "Brayton": "#4F8A5B",
    "Rankine": "#B78846",
}

PRACTICAL_SCREENING = {
    "Otto": {
        "power_density_fit": 4.25,
        "integration_fit": 4.25,
        "thermal_management_fit": 3.75,
        "uav_maturity_fit": 4.25,
        "summary": (
            "Strong packaging simplicity and small-engine maturity, but still slightly "
            "behind Diesel in pure thermodynamic efficiency."
        ),
    },
    "Diesel": {
        "power_density_fit": 3.75,
        "integration_fit": 3.50,
        "thermal_management_fit": 3.50,
        "uav_maturity_fit": 3.75,
        "summary": (
            "Best thermodynamic efficiency and range proxy, offset by heavier "
            "compression-ignition hardware and a tougher integration burden."
        ),
    },
    "Brayton": {
        "power_density_fit": 3.0,
        "integration_fit": 2.5,
        "thermal_management_fit": 2.75,
        "uav_maturity_fit": 2.5,
        "summary": (
            "Aircraft heritage is appealing, but small simple-cycle turbines usually pay "
            "an efficiency and thermal-management penalty at drone scale."
        ),
    },
    "Rankine": {
        "power_density_fit": 1.0,
        "integration_fit": 0.75,
        "thermal_management_fit": 1.0,
        "uav_maturity_fit": 0.75,
        "summary": (
            "A closed steam loop adds boiler, condenser, pump, and fluid-management mass "
            "that is hard to justify for a cargo drone."
        ),
    },
}

OVERALL_SCORE_WEIGHTS = {
    "thermo_score": 0.65,
    "practical_score": 0.35,
}


@dataclass
class CycleResult:
    cycle: str
    thermal_efficiency: float
    net_specific_work_kJ_per_kg: float
    heat_added_kJ_per_kg: float
    main_parameter_name: str
    main_parameter_value: float
    state_summary: str

    def as_dict(self) -> dict[str, float | str]:
        return {
            "cycle": self.cycle,
            "thermal_efficiency": self.thermal_efficiency,
            "net_specific_work_kJ_per_kg": self.net_specific_work_kJ_per_kg,
            "heat_added_kJ_per_kg": self.heat_added_kJ_per_kg,
            "main_parameter_name": self.main_parameter_name,
            "main_parameter_value": self.main_parameter_value,
            "state_summary": self.state_summary,
        }


def ensure_output_dirs() -> None:
    for path in (PACKAGE_DIR, FIGURES_DIR, TABLES_DIR):
        path.mkdir(parents=True, exist_ok=True)


def pretty_parameter_name(name: str) -> str:
    return {
        "compression_ratio": "Compression Ratio",
        "pressure_ratio": "Pressure Ratio",
        "boiler_pressure_MPa": "Boiler Pressure (MPa)",
    }.get(name, name.replace("_", " ").title())


def latex_float(value: float) -> str:
    trimmed = f"{value:.4f}".rstrip("0").rstrip(".")
    return "0" if trimmed == "-0" else trimmed


def air_gas_constant() -> float:
    return AIR_STANDARD["cp_kJ_per_kgK"] - AIR_STANDARD["cv_kJ_per_kgK"]


def evaluate_otto(
    compression_ratio: float,
    heat_added_kJ_per_kg: float | None = None,
) -> CycleResult:
    gamma = AIR_STANDARD["gamma"]
    cv = AIR_STANDARD["cv_kJ_per_kgK"]
    t1 = AIR_STANDARD["T1_K"]
    q_in = (
        heat_added_kJ_per_kg
        if heat_added_kJ_per_kg is not None
        else BASELINE_ASSUMPTIONS["Otto"]["heat_added_kJ_per_kg"]
    )

    t2 = t1 * compression_ratio ** (gamma - 1.0)
    t3 = t2 + q_in / cv
    t4 = t3 / compression_ratio ** (gamma - 1.0)
    q_out = cv * (t4 - t1)
    w_net = q_in - q_out
    eta = w_net / q_in

    return CycleResult(
        cycle="Otto",
        thermal_efficiency=eta,
        net_specific_work_kJ_per_kg=w_net,
        heat_added_kJ_per_kg=q_in,
        main_parameter_name="compression_ratio",
        main_parameter_value=compression_ratio,
        state_summary=(
            f"r={compression_ratio:.1f}, T2={t2:.1f} K, "
            f"T3={t3:.1f} K, T4={t4:.1f} K"
        ),
    )


def evaluate_diesel(
    compression_ratio: float,
    cutoff_ratio: float | None = None,
) -> CycleResult:
    gamma = AIR_STANDARD["gamma"]
    cp = AIR_STANDARD["cp_kJ_per_kgK"]
    cv = AIR_STANDARD["cv_kJ_per_kgK"]
    t1 = AIR_STANDARD["T1_K"]
    rc = (
        cutoff_ratio
        if cutoff_ratio is not None
        else BASELINE_ASSUMPTIONS["Diesel"]["cutoff_ratio"]
    )

    t2 = t1 * compression_ratio ** (gamma - 1.0)
    t3 = t2 * rc
    t4 = t3 * (rc / compression_ratio) ** (gamma - 1.0)
    q_in = cp * (t3 - t2)
    q_out = cv * (t4 - t1)
    w_net = q_in - q_out
    eta = w_net / q_in

    return CycleResult(
        cycle="Diesel",
        thermal_efficiency=eta,
        net_specific_work_kJ_per_kg=w_net,
        heat_added_kJ_per_kg=q_in,
        main_parameter_name="compression_ratio",
        main_parameter_value=compression_ratio,
        state_summary=(
            f"r={compression_ratio:.1f}, rc={rc:.1f}, T2={t2:.1f} K, "
            f"T3={t3:.1f} K, T4={t4:.1f} K"
        ),
    )


def evaluate_brayton(
    pressure_ratio: float,
    turbine_inlet_temperature_K: float | None = None,
) -> CycleResult:
    gamma = AIR_STANDARD["gamma"]
    cp = AIR_STANDARD["cp_kJ_per_kgK"]
    t1 = AIR_STANDARD["T1_K"]
    t3 = (
        turbine_inlet_temperature_K
        if turbine_inlet_temperature_K is not None
        else BASELINE_ASSUMPTIONS["Brayton"]["turbine_inlet_temperature_K"]
    )
    exponent = (gamma - 1.0) / gamma

    t2 = t1 * pressure_ratio ** exponent
    t4 = t3 / pressure_ratio ** exponent
    q_in = cp * (t3 - t2)
    q_out = cp * (t4 - t1)
    w_net = q_in - q_out
    eta = w_net / q_in

    return CycleResult(
        cycle="Brayton",
        thermal_efficiency=eta,
        net_specific_work_kJ_per_kg=w_net,
        heat_added_kJ_per_kg=q_in,
        main_parameter_name="pressure_ratio",
        main_parameter_value=pressure_ratio,
        state_summary=(
            f"rp={pressure_ratio:.1f}, T2={t2:.1f} K, "
            f"T3={t3:.1f} K, T4={t4:.1f} K"
        ),
    )


def evaluate_rankine(
    boiler_pressure_MPa: float,
    condenser_pressure_kPa: float | None = None,
    turbine_inlet_temperature_K: float | None = None,
) -> CycleResult:
    fluid = "Water"
    p_low_kpa = (
        condenser_pressure_kPa
        if condenser_pressure_kPa is not None
        else BASELINE_ASSUMPTIONS["Rankine"]["condenser_pressure_kPa"]
    )
    t3 = (
        turbine_inlet_temperature_K
        if turbine_inlet_temperature_K is not None
        else BASELINE_ASSUMPTIONS["Rankine"]["turbine_inlet_temperature_K"]
    )
    p1_pa = p_low_kpa * 1000.0
    p2_pa = boiler_pressure_MPa * 1_000_000.0

    h1 = PropsSI("H", "P", p1_pa, "Q", 0, fluid) / 1000.0
    rho1 = PropsSI("D", "P", p1_pa, "Q", 0, fluid)
    v1 = 1.0 / rho1

    h2 = h1 + v1 * (p2_pa - p1_pa) / 1000.0
    h3 = PropsSI("H", "P", p2_pa, "T", t3, fluid) / 1000.0
    s3 = PropsSI("S", "P", p2_pa, "T", t3, fluid) / 1000.0
    h4 = PropsSI("H", "P", p1_pa, "S", s3 * 1000.0, fluid) / 1000.0
    quality = float(PropsSI("Q", "P", p1_pa, "S", s3 * 1000.0, fluid))
    temperature_outlet = PropsSI("T", "P", p1_pa, "H", h4 * 1000.0, fluid)

    pump_work = h2 - h1
    turbine_work = h3 - h4
    q_in = h3 - h2
    w_net = turbine_work - pump_work
    eta = w_net / q_in

    return CycleResult(
        cycle="Rankine",
        thermal_efficiency=eta,
        net_specific_work_kJ_per_kg=w_net,
        heat_added_kJ_per_kg=q_in,
        main_parameter_name="boiler_pressure_MPa",
        main_parameter_value=boiler_pressure_MPa,
        state_summary=(
            f"P_high={boiler_pressure_MPa:.1f} MPa, x4={quality:.3f}, "
            f"T4={temperature_outlet:.1f} K"
        ),
    )


def build_practical_screening_table() -> pd.DataFrame:
    rows: list[dict[str, float | str]] = []
    for cycle, payload in PRACTICAL_SCREENING.items():
        score_cols = [
            "power_density_fit",
            "integration_fit",
            "thermal_management_fit",
            "uav_maturity_fit",
        ]
        raw_average = sum(payload[col] for col in score_cols) / (5.0 * len(score_cols))
        row = {
            "cycle": cycle,
            **{col: payload[col] for col in score_cols},
            "practical_score": raw_average,
            "practical_summary": payload["summary"],
        }
        rows.append(row)
    return pd.DataFrame(rows).sort_values("cycle").reset_index(drop=True)


def build_baseline_table() -> pd.DataFrame:
    rows = [
        evaluate_otto(BASELINE_ASSUMPTIONS["Otto"]["compression_ratio"]).as_dict(),
        evaluate_diesel(BASELINE_ASSUMPTIONS["Diesel"]["compression_ratio"]).as_dict(),
        evaluate_brayton(BASELINE_ASSUMPTIONS["Brayton"]["pressure_ratio"]).as_dict(),
        evaluate_rankine(BASELINE_ASSUMPTIONS["Rankine"]["boiler_pressure_MPa"]).as_dict(),
    ]
    df = pd.DataFrame(rows)
    practical = build_practical_screening_table()
    df = df.merge(practical[["cycle", "practical_score", "practical_summary"]], on="cycle")

    power_requirement_kW = MISSION_PROXY["shaft_power_requirement_kW"]
    fuel_mass_kg = MISSION_PROXY["onboard_fuel_mass_kg"]
    fuel_lhv_MJ_per_kg = MISSION_PROXY["fuel_lower_heating_value_MJ_per_kg"]
    cruise_speed_km_per_hr = 3.6 * MISSION_PROXY["cruise_speed_m_per_s"]
    df["required_working_fluid_mass_flow_kg_per_s"] = (
        power_requirement_kW / df["net_specific_work_kJ_per_kg"]
    )
    df["required_heat_input_kW"] = power_requirement_kW / df["thermal_efficiency"]
    df["estimated_endurance_hr"] = (
        fuel_mass_kg
        * fuel_lhv_MJ_per_kg
        * 1000.0
        * df["thermal_efficiency"]
        / power_requirement_kW
        / 3600.0
    )
    df["estimated_range_km"] = df["estimated_endurance_hr"] * cruise_speed_km_per_hr

    best_eta = df["thermal_efficiency"].max()
    df["thermo_score"] = df["thermal_efficiency"] / best_eta
    df["overall_score"] = (
        OVERALL_SCORE_WEIGHTS["thermo_score"] * df["thermo_score"]
        + OVERALL_SCORE_WEIGHTS["practical_score"] * df["practical_score"]
    )
    df["thermal_efficiency_pct"] = 100.0 * df["thermal_efficiency"]
    df["recommended"] = False
    df.loc[df["overall_score"].idxmax(), "recommended"] = True
    return df.sort_values("overall_score", ascending=False).reset_index(drop=True)


def build_sweep_table() -> pd.DataFrame:
    rows: list[dict[str, float | str]] = []
    evaluators = {
        "Otto": lambda x: evaluate_otto(x),
        "Diesel": lambda x: evaluate_diesel(x),
        "Brayton": lambda x: evaluate_brayton(x),
        "Rankine": lambda x: evaluate_rankine(x),
    }

    for cycle, values in SWEEP_RANGES.items():
        results = [evaluators[cycle](float(value)) for value in values]
        for item in results:
            rows.append(
                {
                    **item.as_dict(),
                }
            )

    return pd.DataFrame(rows)


def build_sweep_summary(sweep_df: pd.DataFrame) -> pd.DataFrame:
    rows: list[dict[str, float | str]] = []
    for cycle, group in sweep_df.groupby("cycle", sort=False):
        best = group.loc[group["thermal_efficiency"].idxmax()]
        rows.append(
            {
                "cycle": cycle,
                "peak_efficiency_parameter_name": pretty_parameter_name(
                    str(best["main_parameter_name"])
                ),
                "peak_efficiency_parameter_value": float(best["main_parameter_value"]),
                "peak_efficiency_pct": 100.0 * float(best["thermal_efficiency"]),
                "net_specific_work_at_peak_efficiency_kJ_per_kg": float(
                    best["net_specific_work_kJ_per_kg"]
                ),
                "heat_added_at_peak_efficiency_kJ_per_kg": float(best["heat_added_kJ_per_kg"]),
            }
        )
    return pd.DataFrame(rows).sort_values("cycle").reset_index(drop=True)


def build_mission_proxy_table(baseline_df: pd.DataFrame) -> pd.DataFrame:
    return baseline_df[
        [
            "cycle",
            "required_working_fluid_mass_flow_kg_per_s",
            "required_heat_input_kW",
            "estimated_endurance_hr",
            "estimated_range_km",
        ]
    ].copy()


def build_robustness_summary(baseline_df: pd.DataFrame) -> pd.DataFrame:
    otto = baseline_df[baseline_df["cycle"] == "Otto"].iloc[0]
    diesel = baseline_df[baseline_df["cycle"] == "Diesel"].iloc[0]
    thermo_weight = OVERALL_SCORE_WEIGHTS["thermo_score"]
    practical_weight = OVERALL_SCORE_WEIGHTS["practical_score"]

    otto_practical_tie = (
        thermo_weight * diesel["thermo_score"]
        + practical_weight * diesel["practical_score"]
        - thermo_weight * otto["thermo_score"]
    ) / practical_weight
    diesel_practical_tie = (
        thermo_weight * otto["thermo_score"]
        + practical_weight * otto["practical_score"]
        - thermo_weight * diesel["thermo_score"]
    ) / practical_weight
    thermo_weight_tie = (
        otto["practical_score"] - diesel["practical_score"]
    ) / (
        (diesel["thermo_score"] - otto["thermo_score"])
        + (otto["practical_score"] - diesel["practical_score"])
    )
    normalized_practical_shift = abs(otto["practical_score"] - otto_practical_tie)

    rows = [
        {
            "metric": "Otto overall score",
            "value": float(otto["overall_score"]),
            "units": "normalized score",
        },
        {
            "metric": "Diesel overall score",
            "value": float(diesel["overall_score"]),
            "units": "normalized score",
        },
        {
            "metric": "Thermo weight at tie",
            "value": float(thermo_weight_tie),
            "units": "fraction",
        },
        {
            "metric": "Otto practical score at tie",
            "value": float(otto_practical_tie),
            "units": "normalized score",
        },
        {
            "metric": "Diesel practical score at tie",
            "value": float(diesel_practical_tie),
            "units": "normalized score",
        },
        {
            "metric": "Avg. 0-5 rating shift to flip result",
            "value": float(normalized_practical_shift * 5.0),
            "units": "rating points",
        },
    ]
    return pd.DataFrame(rows)


def export_tables(
    baseline_df: pd.DataFrame,
    mission_df: pd.DataFrame,
    practical_df: pd.DataFrame,
    sweep_df: pd.DataFrame,
    sweep_summary_df: pd.DataFrame,
    robustness_df: pd.DataFrame,
) -> dict[str, str]:
    baseline_csv = TABLES_DIR / "2026-04-10_project-c-baseline-results.csv"
    mission_csv = TABLES_DIR / "2026-04-10_project-c-mission-proxy.csv"
    practical_csv = TABLES_DIR / "2026-04-10_project-c-practical-screening.csv"
    sweep_csv = TABLES_DIR / "2026-04-10_project-c-sweep-results.csv"
    sweep_summary_csv = TABLES_DIR / "2026-04-10_project-c-sweep-summary.csv"
    robustness_csv = TABLES_DIR / "2026-04-10_project-c-robustness-summary.csv"
    baseline_tex = TABLES_DIR / "2026-04-10_project-c-baseline-results.tex"
    mission_tex = TABLES_DIR / "2026-04-10_project-c-mission-proxy.tex"
    practical_tex = TABLES_DIR / "2026-04-10_project-c-practical-screening.tex"
    sweep_summary_tex = TABLES_DIR / "2026-04-10_project-c-sweep-summary.tex"
    robustness_tex = TABLES_DIR / "2026-04-10_project-c-robustness-summary.tex"

    baseline_out = baseline_df.copy()
    baseline_out["thermal_efficiency_pct"] = baseline_out["thermal_efficiency_pct"].round(2)
    baseline_out["net_specific_work_kJ_per_kg"] = baseline_out[
        "net_specific_work_kJ_per_kg"
    ].round(1)
    baseline_out["heat_added_kJ_per_kg"] = baseline_out["heat_added_kJ_per_kg"].round(1)
    baseline_out["required_working_fluid_mass_flow_kg_per_s"] = baseline_out[
        "required_working_fluid_mass_flow_kg_per_s"
    ].round(4)
    baseline_out["required_heat_input_kW"] = baseline_out["required_heat_input_kW"].round(1)
    baseline_out["estimated_endurance_hr"] = baseline_out["estimated_endurance_hr"].round(2)
    baseline_out["estimated_range_km"] = baseline_out["estimated_range_km"].round(1)
    baseline_out["thermo_score"] = baseline_out["thermo_score"].round(3)
    baseline_out["overall_score"] = baseline_out["overall_score"].round(3)
    baseline_out.to_csv(baseline_csv, index=False)

    mission_out = mission_df.copy()
    mission_out["required_working_fluid_mass_flow_kg_per_s"] = mission_out[
        "required_working_fluid_mass_flow_kg_per_s"
    ].round(4)
    mission_out["required_heat_input_kW"] = mission_out["required_heat_input_kW"].round(1)
    mission_out["estimated_endurance_hr"] = mission_out["estimated_endurance_hr"].round(2)
    mission_out["estimated_range_km"] = mission_out["estimated_range_km"].round(1)
    mission_out.to_csv(mission_csv, index=False)

    practical_out = practical_df.copy()
    practical_out["practical_score"] = practical_out["practical_score"].round(3)
    practical_out.to_csv(practical_csv, index=False)

    sweep_out = sweep_df.copy()
    sweep_out["thermal_efficiency"] = sweep_out["thermal_efficiency"].round(6)
    sweep_out["net_specific_work_kJ_per_kg"] = sweep_out["net_specific_work_kJ_per_kg"].round(3)
    sweep_out["heat_added_kJ_per_kg"] = sweep_out["heat_added_kJ_per_kg"].round(3)
    sweep_out.to_csv(sweep_csv, index=False)

    sweep_summary_out = sweep_summary_df.copy()
    sweep_summary_out["peak_efficiency_parameter_value"] = sweep_summary_out[
        "peak_efficiency_parameter_value"
    ].round(2)
    sweep_summary_out["peak_efficiency_pct"] = sweep_summary_out[
        "peak_efficiency_pct"
    ].round(2)
    sweep_summary_out["net_specific_work_at_peak_efficiency_kJ_per_kg"] = sweep_summary_out[
        "net_specific_work_at_peak_efficiency_kJ_per_kg"
    ].round(1)
    sweep_summary_out["heat_added_at_peak_efficiency_kJ_per_kg"] = sweep_summary_out[
        "heat_added_at_peak_efficiency_kJ_per_kg"
    ].round(1)
    sweep_summary_out.to_csv(sweep_summary_csv, index=False)

    robustness_out = robustness_df.copy()
    robustness_out["value"] = robustness_out["value"].round(4)
    robustness_out.to_csv(robustness_csv, index=False)

    baseline_tex.write_text(
        baseline_out[
            [
                "cycle",
                "thermal_efficiency_pct",
                "net_specific_work_kJ_per_kg",
                "heat_added_kJ_per_kg",
                "overall_score",
            ]
        ]
        .rename(
            columns={
                "cycle": "Cycle",
                "thermal_efficiency_pct": "Efficiency (\\%)",
                "net_specific_work_kJ_per_kg": "Net Work (kJ/kg)",
                "heat_added_kJ_per_kg": "Heat Added (kJ/kg)",
                "overall_score": "Overall Score",
            }
        )
        .to_latex(index=False, escape=False, float_format=latex_float)
    )

    mission_tex.write_text(
        mission_out.rename(
            columns={
                "cycle": "Cycle",
                "required_working_fluid_mass_flow_kg_per_s": "Mass Flow (kg/s)",
                "required_heat_input_kW": "Heat Input (kW)",
                "estimated_endurance_hr": "Endurance (hr)",
                "estimated_range_km": "Range (km)",
            }
        ).to_latex(index=False, escape=False, float_format=latex_float)
    )

    practical_tex.write_text(
        practical_out[
            [
                "cycle",
                "power_density_fit",
                "integration_fit",
                "thermal_management_fit",
                "uav_maturity_fit",
                "practical_score",
            ]
        ]
        .rename(
            columns={
                "cycle": "Cycle",
                "power_density_fit": "Power Density",
                "integration_fit": "Integration",
                "thermal_management_fit": "Thermal Mgmt.",
                "uav_maturity_fit": "UAV Maturity",
                "practical_score": "Normalized Score",
            }
        )
        .to_latex(index=False, escape=False, float_format=latex_float)
    )

    sweep_summary_tex.write_text(
        sweep_summary_out.rename(
            columns={
                "cycle": "Cycle",
                "peak_efficiency_parameter_name": "Parameter",
                "peak_efficiency_parameter_value": "Value",
                "peak_efficiency_pct": "Peak Efficiency (\\%)",
                "net_specific_work_at_peak_efficiency_kJ_per_kg": "Net Work (kJ/kg)",
                "heat_added_at_peak_efficiency_kJ_per_kg": "Heat Added (kJ/kg)",
            }
        ).to_latex(index=False, escape=False, float_format=latex_float)
    )

    robustness_tex.write_text(
        robustness_out.rename(
            columns={
                "metric": "Robustness Check",
                "value": "Value",
                "units": "Units",
            }
        ).to_latex(index=False, escape=False, float_format=latex_float)
    )

    return {
        "baseline_csv": str(baseline_csv.relative_to(REPO_ROOT)),
        "mission_csv": str(mission_csv.relative_to(REPO_ROOT)),
        "practical_csv": str(practical_csv.relative_to(REPO_ROOT)),
        "sweep_csv": str(sweep_csv.relative_to(REPO_ROOT)),
        "sweep_summary_csv": str(sweep_summary_csv.relative_to(REPO_ROOT)),
        "robustness_csv": str(robustness_csv.relative_to(REPO_ROOT)),
        "baseline_tex": str(baseline_tex.relative_to(REPO_ROOT)),
        "mission_tex": str(mission_tex.relative_to(REPO_ROOT)),
        "practical_tex": str(practical_tex.relative_to(REPO_ROOT)),
        "sweep_summary_tex": str(sweep_summary_tex.relative_to(REPO_ROOT)),
        "robustness_tex": str(robustness_tex.relative_to(REPO_ROOT)),
    }


def save_figure(fig: plt.Figure, stem: str) -> dict[str, str]:
    outputs = {}
    for suffix in ("png", "pdf", "svg"):
        path = FIGURES_DIR / f"{stem}.{suffix}"
        if suffix == "png":
            fig.savefig(path, dpi=220, bbox_inches="tight")
        else:
            fig.savefig(path, bbox_inches="tight")
        outputs[suffix] = str(path.relative_to(REPO_ROOT))
    plt.close(fig)
    return outputs


def create_baseline_summary_figure(baseline_df: pd.DataFrame) -> dict[str, str]:
    ordered = baseline_df.copy()
    ordered["cycle"] = pd.Categorical(
        ordered["cycle"],
        categories=["Otto", "Diesel", "Brayton", "Rankine"],
        ordered=True,
    )
    ordered = ordered.sort_values("cycle")
    colors = [PLOT_COLORS[cycle] for cycle in ordered["cycle"]]

    plt.style.use("seaborn-v0_8-whitegrid")
    fig = plt.figure(figsize=(12.5, 8.4))
    fig.patch.set_facecolor("#FCFBF7")
    grid = GridSpec(2, 2, figure=fig, height_ratios=[1.0, 1.15])

    ax_eff = fig.add_subplot(grid[0, 0])
    ax_work = fig.add_subplot(grid[0, 1])
    ax_trade = fig.add_subplot(grid[1, :])

    ax_eff.bar(ordered["cycle"], ordered["thermal_efficiency"], color=colors, width=0.65)
    ax_eff.set_title("Baseline Thermal Efficiency")
    ax_eff.set_ylabel("Efficiency")
    ax_eff.yaxis.set_major_formatter(PercentFormatter(1.0))
    ax_eff.set_ylim(0.0, ordered["thermal_efficiency"].max() * 1.20)

    ax_work.bar(
        ordered["cycle"],
        ordered["net_specific_work_kJ_per_kg"],
        color=colors,
        width=0.65,
    )
    ax_work.set_title("Baseline Net Specific Work")
    ax_work.set_ylabel("kJ/kg")
    ax_work.set_ylim(0.0, ordered["net_specific_work_kJ_per_kg"].max() * 1.20)

    for axis, field, fmt in (
        (ax_eff, "thermal_efficiency", "{:.1%}"),
        (ax_work, "net_specific_work_kJ_per_kg", "{:.0f}"),
    ):
        for patch, value in zip(axis.patches, ordered[field], strict=True):
            axis.annotate(
                fmt.format(value),
                (patch.get_x() + patch.get_width() / 2.0, patch.get_height()),
                ha="center",
                va="bottom",
                xytext=(0, 5),
                textcoords="offset points",
                fontsize=9.5,
                color="#1F2933",
            )

    for _, row in ordered.iterrows():
        ax_trade.scatter(
            row["thermal_efficiency"],
            row["net_specific_work_kJ_per_kg"],
            s=750.0 * row["overall_score"],
            color=PLOT_COLORS[row["cycle"]],
            edgecolor="#1F2933",
            linewidth=1.0,
            alpha=0.9,
        )
        label = f"{row['cycle']} ({row['overall_score']:.2f})"
        ax_trade.annotate(
            label,
            (row["thermal_efficiency"], row["net_specific_work_kJ_per_kg"]),
            xytext=(8, 8),
            textcoords="offset points",
            fontsize=9.5,
            color="#111827",
        )

    ax_trade.set_title("Baseline Tradeoff Map")
    ax_trade.set_xlabel("Thermal Efficiency")
    ax_trade.set_ylabel("Net Specific Work (kJ/kg)")
    ax_trade.xaxis.set_major_formatter(PercentFormatter(1.0))

    recommendation = baseline_df.loc[baseline_df["recommended"]].iloc[0]
    fig.suptitle(
        "Project C Final Baseline Comparison for a Cargo/Delivery Drone",
        fontsize=14,
        y=0.98,
    )
    fig.text(
        0.5,
        0.015,
        (
            f"Recommended screening choice: {recommendation['cycle']}. "
            "Overall score blends normalized thermal efficiency with a transparent practical-fit matrix. "
            "Net work is shown for context but not used directly in the cross-cycle score."
        ),
        ha="center",
        fontsize=9.5,
        color="#374151",
    )
    fig.tight_layout(rect=(0.02, 0.04, 1.0, 0.96))
    return save_figure(fig, "2026-04-10_project-c-baseline-summary")


def create_sensitivity_figure(
    sweep_df: pd.DataFrame,
    baseline_df: pd.DataFrame,
) -> dict[str, str]:
    fig, axes = plt.subplots(2, 2, figsize=(13, 9))
    fig.patch.set_facecolor("#FCFBF7")
    plt.style.use("seaborn-v0_8-whitegrid")

    subplot_order = ["Otto", "Diesel", "Brayton", "Rankine"]
    x_labels = {
        "Otto": "Compression Ratio",
        "Diesel": "Compression Ratio",
        "Brayton": "Pressure Ratio",
        "Rankine": "Boiler Pressure (MPa)",
    }

    for axis, cycle in zip(axes.flat, subplot_order, strict=True):
        group = sweep_df[sweep_df["cycle"] == cycle].copy()
        baseline = baseline_df[baseline_df["cycle"] == cycle].iloc[0]
        peak = group.loc[group["thermal_efficiency"].idxmax()]

        axis.plot(
            group["main_parameter_value"],
            100.0 * group["thermal_efficiency"],
            color=PLOT_COLORS[cycle],
            linewidth=2.4,
            label="Efficiency",
        )
        axis.scatter(
            [baseline["main_parameter_value"]],
            [baseline["thermal_efficiency_pct"]],
            color="#111827",
            marker="o",
            s=42,
            zorder=5,
            label="Baseline point",
        )
        axis.scatter(
            [peak["main_parameter_value"]],
            [100.0 * peak["thermal_efficiency"]],
            color="#F59E0B",
            marker="D",
            s=52,
            zorder=6,
            label="Highest efficiency in range",
        )
        axis.set_title(cycle)
        axis.set_xlabel(x_labels[cycle])
        axis.set_ylabel("Efficiency (%)")
        axis.legend(loc="lower right", fontsize=8)

    fig.suptitle(
        "Sensitivity Trends For Each Main Design Variable",
        fontsize=14,
        y=0.98,
    )
    fig.text(
        0.5,
        0.015,
        (
            "The marked diamond in each subplot is the highest-efficiency point inside the chosen sweep range. "
            "These plots show sensitivity, not a fully constrained optimization."
        ),
        ha="center",
        fontsize=9.0,
        color="#374151",
    )
    fig.tight_layout(rect=(0.02, 0.04, 1.0, 0.96))
    return save_figure(fig, "2026-04-10_project-c-sensitivity-sweeps")


def create_mission_proxy_figure(mission_df: pd.DataFrame) -> dict[str, str]:
    ordered = mission_df.copy()
    ordered["cycle"] = pd.Categorical(
        ordered["cycle"],
        categories=["Otto", "Diesel", "Brayton", "Rankine"],
        ordered=True,
    )
    ordered = ordered.sort_values("cycle")
    colors = [PLOT_COLORS[name] for name in ordered["cycle"]]

    plt.style.use("seaborn-v0_8-whitegrid")
    fig, axes = plt.subplots(1, 2, figsize=(12.0, 5.8))
    fig.patch.set_facecolor("#FCFBF7")

    ax_heat, ax_range = axes
    ax_heat.bar(ordered["cycle"], ordered["required_heat_input_kW"], color=colors, width=0.65)
    ax_heat.set_title("Heat Input Needed For 25 kW Shaft Power")
    ax_heat.set_ylabel("kW")

    ax_range.bar(ordered["cycle"], ordered["estimated_range_km"], color=colors, width=0.65)
    ax_range.set_title("Proxy Operating Range")
    ax_range.set_ylabel("km")

    for axis, field, fmt in (
        (ax_heat, "required_heat_input_kW", "{:.0f}"),
        (ax_range, "estimated_range_km", "{:.0f}"),
    ):
        for patch, value in zip(axis.patches, ordered[field], strict=True):
            axis.annotate(
                fmt.format(value),
                (patch.get_x() + patch.get_width() / 2.0, patch.get_height()),
                ha="center",
                va="bottom",
                xytext=(0, 5),
                textcoords="offset points",
                fontsize=9.5,
                color="#1F2933",
            )

    fig.suptitle(
        "Notional Mission Proxy For A Medium Cargo/Delivery Drone",
        fontsize=14,
        y=0.98,
    )
    fig.text(
        0.5,
        0.015,
        (
            "Proxy assumptions: 25 kW shaft-power requirement, 15 kg onboard fuel, "
            "43 MJ/kg fuel energy, and 22 m/s cruise speed."
        ),
        ha="center",
        fontsize=9.0,
        color="#374151",
    )
    fig.tight_layout(rect=(0.02, 0.04, 1.0, 0.96))
    return save_figure(fig, "2026-04-10_project-c-mission-proxy")


def create_cycle_ts_figure() -> dict[str, str]:
    plt.style.use("seaborn-v0_8-whitegrid")
    fig, axes = plt.subplots(2, 2, figsize=(12.5, 9))
    fig.patch.set_facecolor("#FCFBF7")
    gamma = AIR_STANDARD["gamma"]
    cp = AIR_STANDARD["cp_kJ_per_kgK"]
    cv = AIR_STANDARD["cv_kJ_per_kgK"]

    # Otto
    ax = axes[0, 0]
    r = BASELINE_ASSUMPTIONS["Otto"]["compression_ratio"]
    q_in = BASELINE_ASSUMPTIONS["Otto"]["heat_added_kJ_per_kg"]
    t1 = AIR_STANDARD["T1_K"]
    t2 = t1 * r ** (gamma - 1.0)
    t3 = t2 + q_in / cv
    t4 = t3 / r ** (gamma - 1.0)
    s = np.array([0.0, 0.0, cv * math.log(t3 / t2), cv * math.log(t3 / t2), 0.0])
    t = np.array([t1, t2, t3, t4, t1])
    ax.plot(s, t, color=PLOT_COLORS["Otto"], linewidth=2.4)
    ax.scatter(s[:-1], t[:-1], color=PLOT_COLORS["Otto"], zorder=5)
    for idx, (sx, tx) in enumerate(zip(s[:-1], t[:-1], strict=True), start=1):
        ax.annotate(str(idx), (sx, tx), xytext=(6, 6), textcoords="offset points", fontsize=9)
    ax.set_title("Otto T-s Schematic")
    ax.set_xlabel("Specific Entropy Change (kJ/kg-K, relative)")
    ax.set_ylabel("Temperature (K)")

    # Diesel
    ax = axes[0, 1]
    r = BASELINE_ASSUMPTIONS["Diesel"]["compression_ratio"]
    rc = BASELINE_ASSUMPTIONS["Diesel"]["cutoff_ratio"]
    t2 = t1 * r ** (gamma - 1.0)
    t3 = t2 * rc
    t4 = t3 * (rc / r) ** (gamma - 1.0)
    s = np.array([0.0, 0.0, cp * math.log(t3 / t2), cp * math.log(t3 / t2), 0.0])
    t = np.array([t1, t2, t3, t4, t1])
    ax.plot(s, t, color=PLOT_COLORS["Diesel"], linewidth=2.4)
    ax.scatter(s[:-1], t[:-1], color=PLOT_COLORS["Diesel"], zorder=5)
    for idx, (sx, tx) in enumerate(zip(s[:-1], t[:-1], strict=True), start=1):
        ax.annotate(str(idx), (sx, tx), xytext=(6, 6), textcoords="offset points", fontsize=9)
    ax.set_title("Diesel T-s Schematic")
    ax.set_xlabel("Specific Entropy Change (kJ/kg-K, relative)")
    ax.set_ylabel("Temperature (K)")

    # Brayton
    ax = axes[1, 0]
    rp = BASELINE_ASSUMPTIONS["Brayton"]["pressure_ratio"]
    t3 = BASELINE_ASSUMPTIONS["Brayton"]["turbine_inlet_temperature_K"]
    exponent = (gamma - 1.0) / gamma
    t2 = t1 * rp ** exponent
    t4 = t3 / rp ** exponent
    s = np.array([0.0, 0.0, cp * math.log(t3 / t2), cp * math.log(t3 / t2), 0.0])
    t = np.array([t1, t2, t3, t4, t1])
    ax.plot(s, t, color=PLOT_COLORS["Brayton"], linewidth=2.4)
    ax.scatter(s[:-1], t[:-1], color=PLOT_COLORS["Brayton"], zorder=5)
    for idx, (sx, tx) in enumerate(zip(s[:-1], t[:-1], strict=True), start=1):
        ax.annotate(str(idx), (sx, tx), xytext=(6, 6), textcoords="offset points", fontsize=9)
    ax.set_title("Brayton T-s Schematic")
    ax.set_xlabel("Specific Entropy Change (kJ/kg-K, relative)")
    ax.set_ylabel("Temperature (K)")

    # Rankine
    ax = axes[1, 1]
    fluid = "Water"
    p_low = BASELINE_ASSUMPTIONS["Rankine"]["condenser_pressure_kPa"] * 1000.0
    p_high = BASELINE_ASSUMPTIONS["Rankine"]["boiler_pressure_MPa"] * 1_000_000.0
    t3 = BASELINE_ASSUMPTIONS["Rankine"]["turbine_inlet_temperature_K"]

    h1 = PropsSI("H", "P", p_low, "Q", 0, fluid)
    s1 = PropsSI("S", "P", p_low, "Q", 0, fluid) / 1000.0
    t1_rankine = PropsSI("T", "P", p_low, "Q", 0, fluid)
    rho1 = PropsSI("D", "P", p_low, "Q", 0, fluid)
    h2 = h1 + (1.0 / rho1) * (p_high - p_low)
    s2 = PropsSI("S", "P", p_high, "H", h2, fluid) / 1000.0
    t2_rankine = PropsSI("T", "P", p_high, "H", h2, fluid)
    h3 = PropsSI("H", "P", p_high, "T", t3, fluid)
    s3 = PropsSI("S", "P", p_high, "T", t3, fluid) / 1000.0
    h4 = PropsSI("H", "P", p_low, "S", s3 * 1000.0, fluid)
    s4 = PropsSI("S", "P", p_low, "H", h4, fluid) / 1000.0
    t4_rankine = PropsSI("T", "P", p_low, "H", h4, fluid)
    q4 = float(PropsSI("Q", "P", p_low, "H", h4, fluid))

    dome_temperatures = np.linspace(280.0, 640.0, 300)
    sat_liq_s = []
    sat_vap_s = []
    sat_t = []
    for temperature in dome_temperatures:
        try:
            sat_liq_s.append(PropsSI("S", "T", temperature, "Q", 0, fluid) / 1000.0)
            sat_vap_s.append(PropsSI("S", "T", temperature, "Q", 1, fluid) / 1000.0)
            sat_t.append(temperature)
        except ValueError:
            continue
    ax.plot(sat_liq_s, sat_t, color="#9CA3AF", linewidth=1.2)
    ax.plot(sat_vap_s, sat_t, color="#9CA3AF", linewidth=1.2)

    pump_s = np.linspace(s1, s2, 12)
    pump_t = np.linspace(t1_rankine, t2_rankine, 12)
    heat_h = np.linspace(h2, h3, 60)
    heat_s = []
    heat_t = []
    for enthalpy in heat_h:
        heat_s.append(PropsSI("S", "P", p_high, "H", enthalpy, fluid) / 1000.0)
        heat_t.append(PropsSI("T", "P", p_high, "H", enthalpy, fluid))
    expansion_p = np.geomspace(p_high, p_low, 60)
    expansion_s = []
    expansion_t = []
    for pressure in expansion_p:
        expansion_s.append(PropsSI("S", "P", pressure, "S", s3 * 1000.0, fluid) / 1000.0)
        expansion_t.append(PropsSI("T", "P", pressure, "S", s3 * 1000.0, fluid))
    if 0.0 <= q4 <= 1.0:
        condense_q = np.linspace(q4, 0.0, 40)
        condense_s = [
            PropsSI("S", "P", p_low, "Q", quality, fluid) / 1000.0 for quality in condense_q
        ]
        condense_t = [PropsSI("T", "P", p_low, "Q", quality, fluid) for quality in condense_q]
    else:
        condense_s = np.linspace(s4, s1, 20)
        condense_t = np.linspace(t4_rankine, t1_rankine, 20)

    for s_vals, t_vals in (
        (pump_s, pump_t),
        (heat_s, heat_t),
        (expansion_s, expansion_t),
        (condense_s, condense_t),
    ):
        ax.plot(s_vals, t_vals, color=PLOT_COLORS["Rankine"], linewidth=2.2)
    rankine_s = [s1, s2, s3, s4]
    rankine_t = [t1_rankine, t2_rankine, t3, t4_rankine]
    ax.scatter(rankine_s, rankine_t, color=PLOT_COLORS["Rankine"], zorder=5)
    for idx, (sx, tx) in enumerate(zip(rankine_s, rankine_t, strict=True), start=1):
        ax.annotate(str(idx), (sx, tx), xytext=(6, 6), textcoords="offset points", fontsize=9)
    ax.set_title("Rankine T-s Diagram")
    ax.set_xlabel("Specific Entropy (kJ/kg-K)")
    ax.set_ylabel("Temperature (K)")

    fig.suptitle(
        "Idealized Cycle-State Diagrams Used In The Screening Study",
        fontsize=14,
        y=0.98,
    )
    fig.text(
        0.5,
        0.015,
        (
            "The Otto, Diesel, and Brayton plots are constant-specific-heat schematics. "
            "The Rankine plot uses CoolProp water properties for the baseline steam cycle."
        ),
        ha="center",
        fontsize=9.0,
        color="#374151",
    )
    fig.tight_layout(rect=(0.02, 0.04, 1.0, 0.96))
    return save_figure(fig, "2026-04-10_project-c-cycle-ts-diagrams")


def create_cycle_pv_figure() -> dict[str, str]:
    plt.style.use("seaborn-v0_8-whitegrid")
    fig, axes = plt.subplots(2, 2, figsize=(12.5, 9))
    fig.patch.set_facecolor("#FCFBF7")
    gamma = AIR_STANDARD["gamma"]

    # Otto
    ax = axes[0, 0]
    r = BASELINE_ASSUMPTIONS["Otto"]["compression_ratio"]
    q_in = BASELINE_ASSUMPTIONS["Otto"]["heat_added_kJ_per_kg"]
    t1 = AIR_STANDARD["T1_K"]
    t2 = t1 * r ** (gamma - 1.0)
    t3 = t2 + q_in / AIR_STANDARD["cv_kJ_per_kgK"]
    p1 = 1.0
    v1 = 1.0
    v2 = v1 / r
    p2 = p1 * r ** gamma
    p3 = p2 * (t3 / t2)
    v12 = np.linspace(v1, v2, 80)
    p12 = p1 * (v1 / v12) ** gamma
    v34 = np.linspace(v2, v1, 80)
    p34 = p3 * (v2 / v34) ** gamma
    ax.plot(v12, p12, color=PLOT_COLORS["Otto"], linewidth=2.2)
    ax.plot([v2, v2], [p2, p3], color=PLOT_COLORS["Otto"], linewidth=2.2)
    ax.plot(v34, p34, color=PLOT_COLORS["Otto"], linewidth=2.2)
    ax.plot([v1, v1], [p34[-1], p1], color=PLOT_COLORS["Otto"], linewidth=2.2)
    ax.scatter([v1, v2, v2, v1], [p1, p2, p3, p34[-1]], color=PLOT_COLORS["Otto"], zorder=5)
    ax.set_title("Otto P-v Schematic")
    ax.set_xlabel("Specific Volume (relative)")
    ax.set_ylabel("Pressure (relative)")

    # Diesel
    ax = axes[0, 1]
    r = BASELINE_ASSUMPTIONS["Diesel"]["compression_ratio"]
    rc = BASELINE_ASSUMPTIONS["Diesel"]["cutoff_ratio"]
    t2 = t1 * r ** (gamma - 1.0)
    t3 = t2 * rc
    p1 = 1.0
    v1 = 1.0
    v2 = v1 / r
    v3 = rc * v2
    p2 = p1 * r ** gamma
    v12 = np.linspace(v1, v2, 80)
    p12 = p1 * (v1 / v12) ** gamma
    v34 = np.linspace(v3, v1, 80)
    p34 = p2 * (v3 / v34) ** gamma
    ax.plot(v12, p12, color=PLOT_COLORS["Diesel"], linewidth=2.2)
    ax.plot([v2, v3], [p2, p2], color=PLOT_COLORS["Diesel"], linewidth=2.2)
    ax.plot(v34, p34, color=PLOT_COLORS["Diesel"], linewidth=2.2)
    ax.plot([v1, v1], [p34[-1], p1], color=PLOT_COLORS["Diesel"], linewidth=2.2)
    ax.scatter([v1, v2, v3, v1], [p1, p2, p2, p34[-1]], color=PLOT_COLORS["Diesel"], zorder=5)
    ax.set_title("Diesel P-v Schematic")
    ax.set_xlabel("Specific Volume (relative)")
    ax.set_ylabel("Pressure (relative)")

    # Brayton
    ax = axes[1, 0]
    rp = BASELINE_ASSUMPTIONS["Brayton"]["pressure_ratio"]
    t3 = BASELINE_ASSUMPTIONS["Brayton"]["turbine_inlet_temperature_K"]
    exponent = (gamma - 1.0) / gamma
    t2 = t1 * rp ** exponent
    t4 = t3 / rp ** exponent
    p1 = 1.0
    p2 = rp
    v1 = 1.0
    v2 = t2 / (t1 * p2)
    v3 = t3 / (t1 * p2)
    v4 = t4 / t1
    v12 = np.linspace(v1, v2, 80)
    p12 = p1 * (v1 / v12) ** gamma
    v34 = np.linspace(v3, v4, 80)
    p34 = p2 * (v3 / v34) ** gamma
    ax.plot(v12, p12, color=PLOT_COLORS["Brayton"], linewidth=2.2)
    ax.plot([v2, v3], [p2, p2], color=PLOT_COLORS["Brayton"], linewidth=2.2)
    ax.plot(v34, p34, color=PLOT_COLORS["Brayton"], linewidth=2.2)
    ax.plot([v4, v1], [p1, p1], color=PLOT_COLORS["Brayton"], linewidth=2.2)
    ax.scatter([v1, v2, v3, v4], [p1, p2, p2, p1], color=PLOT_COLORS["Brayton"], zorder=5)
    ax.set_title("Brayton P-v Schematic")
    ax.set_xlabel("Specific Volume (relative)")
    ax.set_ylabel("Pressure (relative)")

    # Rankine
    ax = axes[1, 1]
    fluid = "Water"
    p_low = BASELINE_ASSUMPTIONS["Rankine"]["condenser_pressure_kPa"] * 1000.0
    p_high = BASELINE_ASSUMPTIONS["Rankine"]["boiler_pressure_MPa"] * 1_000_000.0
    t3 = BASELINE_ASSUMPTIONS["Rankine"]["turbine_inlet_temperature_K"]
    h1 = PropsSI("H", "P", p_low, "Q", 0, fluid)
    rho1 = PropsSI("D", "P", p_low, "Q", 0, fluid)
    v1_rankine = 1.0 / rho1
    h2 = h1 + v1_rankine * (p_high - p_low)
    v2_rankine = 1.0 / PropsSI("D", "P", p_high, "H", h2, fluid)
    s3 = PropsSI("S", "P", p_high, "T", t3, fluid)
    h3 = PropsSI("H", "P", p_high, "T", t3, fluid)
    v3_rankine = 1.0 / PropsSI("D", "P", p_high, "H", h3, fluid)
    h4 = PropsSI("H", "P", p_low, "S", s3, fluid)
    v4_rankine = 1.0 / PropsSI("D", "P", p_low, "H", h4, fluid)
    ax.plot(
        [v1_rankine, v2_rankine, v3_rankine, v4_rankine, v1_rankine],
        [p_low / 1000.0, p_high / 1000.0, p_high / 1000.0, p_low / 1000.0, p_low / 1000.0],
        color=PLOT_COLORS["Rankine"],
        linewidth=2.2,
    )
    ax.scatter(
        [v1_rankine, v2_rankine, v3_rankine, v4_rankine],
        [p_low / 1000.0, p_high / 1000.0, p_high / 1000.0, p_low / 1000.0],
        color=PLOT_COLORS["Rankine"],
        zorder=5,
    )
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_title("Rankine P-v Schematic")
    ax.set_xlabel("Specific Volume (m$^3$/kg)")
    ax.set_ylabel("Pressure (kPa)")

    fig.suptitle(
        "Idealized P-v Diagrams Used In The Screening Study",
        fontsize=14,
        y=0.98,
    )
    fig.text(
        0.5,
        0.015,
        (
            "Otto, Diesel, and Brayton are schematic relative-coordinate plots. "
            "Rankine uses log scales with baseline water-property state points."
        ),
        ha="center",
        fontsize=9.0,
        color="#374151",
    )
    fig.tight_layout(rect=(0.02, 0.04, 1.0, 0.96))
    return save_figure(fig, "2026-04-10_project-c-cycle-pv-diagrams")


def export_json_summary(
    baseline_df: pd.DataFrame,
    mission_df: pd.DataFrame,
    practical_df: pd.DataFrame,
    sweep_summary_df: pd.DataFrame,
    robustness_df: pd.DataFrame,
    figure_outputs: dict[str, dict[str, str]],
    table_outputs: dict[str, str],
) -> str:
    path = PACKAGE_DIR / "2026-04-10_project-c-analysis-summary.json"
    recommended = baseline_df.loc[baseline_df["recommended"]].iloc[0]
    payload = {
        "project": "Project C thermodynamic cycle comparison",
        "application": "Cargo/delivery drone",
        "analysis_type": "Idealized screening study with transparent practical-fit matrix",
        "assumptions": {
            "air_standard": AIR_STANDARD,
            "baseline_cycle_assumptions": BASELINE_ASSUMPTIONS,
            "mission_proxy": MISSION_PROXY,
            "sweep_ranges": {
                key: [float(value) for value in values]
                for key, values in SWEEP_RANGES.items()
            },
            "overall_score_weights": OVERALL_SCORE_WEIGHTS,
        },
        "recommendation": {
            "cycle": recommended["cycle"],
            "overall_score": float(recommended["overall_score"]),
            "summary": str(recommended["practical_summary"]),
            "state_summary": str(recommended["state_summary"]),
        },
        "baseline_results": baseline_df.to_dict(orient="records"),
        "mission_proxy_results": mission_df.to_dict(orient="records"),
        "practical_screening": practical_df.to_dict(orient="records"),
        "sweep_summary": sweep_summary_df.to_dict(orient="records"),
        "robustness_summary": robustness_df.to_dict(orient="records"),
        "figures": figure_outputs,
        "tables": table_outputs,
    }
    path.write_text(json.dumps(payload, indent=2))
    return str(path.relative_to(REPO_ROOT))


def print_console_summary(
    baseline_df: pd.DataFrame,
    mission_df: pd.DataFrame,
    sweep_summary_df: pd.DataFrame,
    robustness_df: pd.DataFrame,
    figure_outputs: dict[str, dict[str, str]],
    table_outputs: dict[str, str],
    summary_json: str,
) -> None:
    display = baseline_df[
        [
            "cycle",
            "thermal_efficiency_pct",
            "net_specific_work_kJ_per_kg",
            "heat_added_kJ_per_kg",
            "overall_score",
        ]
    ].copy()
    display = display.rename(
        columns={
            "cycle": "Cycle",
            "thermal_efficiency_pct": "Efficiency (%)",
            "net_specific_work_kJ_per_kg": "Net Work (kJ/kg)",
            "heat_added_kJ_per_kg": "Heat Added (kJ/kg)",
            "overall_score": "Overall Score",
        }
    )
    print("\nFinal Project C baseline comparison\n")
    print(
        display.to_string(
            index=False,
            formatters={
                "Efficiency (%)": "{:.2f}".format,
                "Net Work (kJ/kg)": "{:.1f}".format,
                "Heat Added (kJ/kg)": "{:.1f}".format,
                "Overall Score": "{:.3f}".format,
            },
        )
    )

    recommended = baseline_df.loc[baseline_df["recommended"]].iloc[0]
    print("\nRecommendation")
    print(f"- Selected cycle: {recommended['cycle']}")
    print(f"- Why: {recommended['practical_summary']}")
    print(f"- Baseline state summary: {recommended['state_summary']}")

    print("\nMission proxy highlights")
    mission_display = mission_df.copy().rename(
        columns={
            "cycle": "Cycle",
            "required_working_fluid_mass_flow_kg_per_s": "Mass Flow (kg/s)",
            "required_heat_input_kW": "Heat Input (kW)",
            "estimated_endurance_hr": "Endurance (hr)",
            "estimated_range_km": "Range (km)",
        }
    )
    print(
        mission_display.to_string(
            index=False,
            formatters={
                "Mass Flow (kg/s)": "{:.4f}".format,
                "Heat Input (kW)": "{:.1f}".format,
                "Endurance (hr)": "{:.2f}".format,
                "Range (km)": "{:.1f}".format,
            },
        )
    )

    print("\nPeak-efficiency points inside sweep ranges")
    for _, row in sweep_summary_df.iterrows():
        print(
            "- "
            f"{row['cycle']}: best {row['peak_efficiency_parameter_name']}="
            f"{row['peak_efficiency_parameter_value']:.2f}, "
            f"eta={row['peak_efficiency_pct']:.2f}%, "
            f"w_net={row['net_specific_work_at_peak_efficiency_kJ_per_kg']:.1f} kJ/kg"
        )

    print("\nRobustness notes")
    for _, row in robustness_df.iterrows():
        print(f"- {row['metric']}: {row['value']:.4f} {row['units']}")

    print("\nFiles written")
    for label, path in table_outputs.items():
        print(f"- {label}: {path}")
    for figure_name, outputs in figure_outputs.items():
        for file_type, path in outputs.items():
            print(f"- {figure_name}.{file_type}: {path}")
    print(f"- summary_json: {summary_json}")


def main() -> int:
    ensure_output_dirs()
    practical_df = build_practical_screening_table()
    baseline_df = build_baseline_table()
    mission_df = build_mission_proxy_table(baseline_df)
    sweep_df = build_sweep_table()
    sweep_summary_df = build_sweep_summary(sweep_df)
    robustness_df = build_robustness_summary(baseline_df)

    table_outputs = export_tables(
        baseline_df,
        mission_df,
        practical_df,
        sweep_df,
        sweep_summary_df,
        robustness_df,
    )
    figure_outputs = {
        "baseline_summary": create_baseline_summary_figure(baseline_df),
        "sensitivity_sweeps": create_sensitivity_figure(sweep_df, baseline_df),
        "cycle_ts_diagrams": create_cycle_ts_figure(),
        "cycle_pv_diagrams": create_cycle_pv_figure(),
        "mission_proxy": create_mission_proxy_figure(mission_df),
    }
    summary_json = export_json_summary(
        baseline_df,
        mission_df,
        practical_df,
        sweep_summary_df,
        robustness_df,
        figure_outputs,
        table_outputs,
    )
    print_console_summary(
        baseline_df,
        mission_df,
        sweep_summary_df,
        robustness_df,
        figure_outputs,
        table_outputs,
        summary_json,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
