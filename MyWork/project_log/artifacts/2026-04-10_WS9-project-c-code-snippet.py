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
