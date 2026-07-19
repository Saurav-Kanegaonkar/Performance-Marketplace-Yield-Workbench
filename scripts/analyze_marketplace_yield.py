"""Analyze marketplace campaign yield, segment lift, and traffic anomalies."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
OUTPUT_DIR = ROOT / "analysis" / "outputs"
IMAGE_DIR = ROOT / "docs" / "images"


def safe_div(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
    return numerator.div(denominator.replace(0, np.nan)).fillna(0)


def load_data() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    spend = pd.read_csv(DATA_DIR / "campaign_spend.csv", parse_dates=["date"])
    sessions = pd.read_csv(DATA_DIR / "consumer_sessions.csv", parse_dates=["date"])
    leads = pd.read_csv(DATA_DIR / "lead_outcomes.csv", parse_dates=["date"])
    quality = pd.read_csv(DATA_DIR / "partner_quality_events.csv", parse_dates=["date"])
    benchmarks = pd.read_csv(DATA_DIR / "competitive_benchmarks.csv", parse_dates=["week_start"])
    return spend, sessions, leads, quality, benchmarks


def summarize_performance(spend: pd.DataFrame, leads: pd.DataFrame, sessions: pd.DataFrame) -> pd.DataFrame:
    spend_agg = spend.groupby(["campaign_id", "vertical", "channel", "partner"], as_index=False).agg(
        spend_usd=("spend_usd", "sum"),
        impressions=("impressions", "sum"),
        clicks=("clicks", "sum"),
    )
    lead_agg = leads.groupby(["campaign_id", "vertical", "channel", "partner"], as_index=False).agg(
        inquiries=("inquiries", "sum"),
        qualified_leads=("qualified_leads", "sum"),
        customers=("customers", "sum"),
        estimated_revenue_usd=("estimated_revenue_usd", "sum"),
    )
    session_agg = sessions.groupby("campaign_id", as_index=False).agg(
        sessions=("sessions", "sum"),
        avg_intent=("search_intent_score", "mean"),
        avg_competition=("competition_index", "mean"),
    )
    summary = spend_agg.merge(lead_agg, on=["campaign_id", "vertical", "channel", "partner"]).merge(session_agg, on="campaign_id")
    summary["ctr"] = safe_div(summary["clicks"], summary["impressions"])
    summary["inquiry_rate"] = safe_div(summary["inquiries"], summary["sessions"])
    summary["match_rate"] = safe_div(summary["qualified_leads"], summary["inquiries"])
    summary["customer_rate"] = safe_div(summary["customers"], summary["qualified_leads"])
    summary["cpql_usd"] = safe_div(summary["spend_usd"], summary["qualified_leads"])
    summary["roas"] = safe_div(summary["estimated_revenue_usd"], summary["spend_usd"])
    return summary.sort_values("estimated_revenue_usd", ascending=False)


def segment_scorecard(spend: pd.DataFrame, leads: pd.DataFrame, sessions: pd.DataFrame, benchmarks: pd.DataFrame) -> pd.DataFrame:
    campaign_spend = spend.groupby(["date", "campaign_id"], as_index=False).agg(spend_usd=("spend_usd", "sum"))
    segment_mix = leads.groupby(["date", "campaign_id", "vertical", "channel", "segment"], as_index=False).agg(
        inquiries=("inquiries", "sum"),
        qualified_leads=("qualified_leads", "sum"),
        customers=("customers", "sum"),
        estimated_revenue_usd=("estimated_revenue_usd", "sum"),
    )
    segment_sessions = sessions.groupby(["date", "campaign_id", "segment"], as_index=False).agg(
        sessions=("sessions", "sum"),
        competition_index=("competition_index", "mean"),
        search_intent_score=("search_intent_score", "mean"),
    )
    segment = segment_mix.merge(segment_sessions, on=["date", "campaign_id", "segment"]).merge(campaign_spend, on=["date", "campaign_id"])
    segment["spend_allocated_usd"] = segment["spend_usd"] * safe_div(segment["sessions"], segment.groupby(["date", "campaign_id"])["sessions"].transform("sum"))
    agg = segment.groupby(["vertical", "channel", "segment"], as_index=False).agg(
        spend_allocated_usd=("spend_allocated_usd", "sum"),
        sessions=("sessions", "sum"),
        inquiries=("inquiries", "sum"),
        qualified_leads=("qualified_leads", "sum"),
        customers=("customers", "sum"),
        estimated_revenue_usd=("estimated_revenue_usd", "sum"),
        competition_index=("competition_index", "mean"),
        search_intent_score=("search_intent_score", "mean"),
    )
    agg["match_rate"] = safe_div(agg["qualified_leads"], agg["inquiries"])
    agg["cpql_usd"] = safe_div(agg["spend_allocated_usd"], agg["qualified_leads"])
    agg["roas"] = safe_div(agg["estimated_revenue_usd"], agg["spend_allocated_usd"])
    baseline = agg.groupby(["vertical", "channel"])["match_rate"].transform("mean")
    agg["segment_lift_vs_channel"] = agg["match_rate"] - baseline

    latest_benchmarks = benchmarks.groupby(["vertical", "channel"], as_index=False).tail(1)
    agg = agg.merge(latest_benchmarks[["vertical", "channel", "market_cpql_usd", "market_match_rate"]], on=["vertical", "channel"], how="left")
    agg["cpql_advantage_vs_market"] = safe_div(agg["market_cpql_usd"] - agg["cpql_usd"], agg["market_cpql_usd"])
    agg["opportunity_score"] = (
        agg["segment_lift_vs_channel"] * 100
        + agg["cpql_advantage_vs_market"] * 18
        + np.log1p(agg["qualified_leads"]) / 3
        - agg["competition_index"] * 3
    )
    return agg.sort_values("opportunity_score", ascending=False)


def detect_anomalies(spend: pd.DataFrame, leads: pd.DataFrame, quality: pd.DataFrame) -> pd.DataFrame:
    daily = spend.groupby(["date", "campaign_id", "vertical", "channel", "partner"], as_index=False).agg(
        spend_usd=("spend_usd", "sum"),
        clicks=("clicks", "sum"),
    ).merge(
        leads.groupby(["date", "campaign_id", "vertical", "channel", "partner"], as_index=False).agg(
            inquiries=("inquiries", "sum"),
            qualified_leads=("qualified_leads", "sum"),
            customers=("customers", "sum"),
            revenue=("estimated_revenue_usd", "sum"),
        ),
        on=["date", "campaign_id", "vertical", "channel", "partner"],
    ).merge(
        quality[["date", "campaign_id", "invalid_clicks", "duplicate_lead_rate", "bot_score", "publisher_quality_score"]],
        on=["date", "campaign_id"],
        how="left",
    )
    daily["match_rate"] = safe_div(daily["qualified_leads"], daily["inquiries"])
    daily["cpql_usd"] = safe_div(daily["spend_usd"], daily["qualified_leads"])
    daily["invalid_click_rate"] = safe_div(daily["invalid_clicks"], daily["clicks"])
    daily["roas"] = safe_div(daily["revenue"], daily["spend_usd"])

    grouped = []
    for campaign_id, group in daily.groupby("campaign_id"):
        group = group.sort_values("date").copy()
        group["match_14d_mean"] = group["match_rate"].rolling(14, min_periods=7).mean().shift(1)
        group["cpql_14d_mean"] = group["cpql_usd"].rolling(14, min_periods=7).mean().shift(1)
        group["invalid_14d_mean"] = group["invalid_click_rate"].rolling(14, min_periods=7).mean().shift(1)
        grouped.append(group)
    scored = pd.concat(grouped, ignore_index=True)
    scored["match_rate_drop"] = scored["match_14d_mean"] - scored["match_rate"]
    scored["cpql_spike_ratio"] = safe_div(scored["cpql_usd"], scored["cpql_14d_mean"])
    scored["invalid_rate_lift"] = scored["invalid_click_rate"] - scored["invalid_14d_mean"]

    conditions = [
        scored["match_rate_drop"] > 0.10,
        scored["cpql_spike_ratio"] > 1.35,
        scored["invalid_rate_lift"] > 0.045,
        scored["duplicate_lead_rate"] > 0.035,
        scored["bot_score"] > 0.065,
    ]
    labels = [
        "match-rate drop",
        "CPQL spike",
        "invalid-click lift",
        "duplicate pressure",
        "bot-score pressure",
    ]
    scored["anomaly_flags"] = [
        "; ".join(label for condition, label in zip(row_conditions, labels) if condition)
        for row_conditions in zip(*conditions)
    ]
    scored["estimated_exposure_usd"] = np.where(
        scored["anomaly_flags"].str.len() > 0,
        scored["spend_usd"] * (scored["cpql_spike_ratio"].clip(lower=1, upper=3) - 1)
        + scored["invalid_clicks"] * safe_div(scored["spend_usd"], scored["clicks"]),
        0,
    )
    return scored[scored["anomaly_flags"].str.len() > 0].sort_values("estimated_exposure_usd", ascending=False)


def predictive_baseline(leads: pd.DataFrame, sessions: pd.DataFrame, spend: pd.DataFrame) -> dict[str, float]:
    daily = leads.groupby(["date", "campaign_id", "vertical", "channel"], as_index=False).agg(
        qualified_leads=("qualified_leads", "sum"),
        inquiries=("inquiries", "sum"),
        revenue=("estimated_revenue_usd", "sum"),
    ).merge(
        sessions.groupby(["date", "campaign_id"], as_index=False).agg(
            sessions=("sessions", "sum"),
            intent=("search_intent_score", "mean"),
            competition=("competition_index", "mean"),
        ),
        on=["date", "campaign_id"],
    ).merge(
        spend.groupby(["date", "campaign_id"], as_index=False).agg(spend=("spend_usd", "sum"), clicks=("clicks", "sum")),
        on=["date", "campaign_id"],
    ).sort_values(["campaign_id", "date"])
    daily["target_next_day_qualified_leads"] = daily.groupby("campaign_id")["qualified_leads"].shift(-1)
    model_data = daily.dropna(subset=["target_next_day_qualified_leads"]).copy()
    y = model_data["target_next_day_qualified_leads"].astype(float).to_numpy()
    model_data["rolling_7d_qualified_leads"] = (
        model_data.groupby("campaign_id")["qualified_leads"].transform(lambda item: item.rolling(7, min_periods=2).mean())
    )
    rolling_qualified = model_data.groupby("campaign_id")["qualified_leads"].transform(lambda item: item.rolling(7, min_periods=2).sum())
    rolling_inquiries = model_data.groupby("campaign_id")["inquiries"].transform(lambda item: item.rolling(7, min_periods=2).sum())
    model_data["rolling_7d_match_rate"] = safe_div(rolling_qualified, rolling_inquiries)
    model_data["rolling_7d_qualified_leads"] = model_data["rolling_7d_qualified_leads"].fillna(model_data["qualified_leads"])
    model_data["rolling_7d_match_rate"] = model_data["rolling_7d_match_rate"].fillna(safe_div(model_data["qualified_leads"], model_data["inquiries"]))
    split = int(len(model_data) * 0.78)
    predictions = (
        0.58 * model_data["qualified_leads"].iloc[split:].to_numpy()
        + 0.27 * model_data["rolling_7d_qualified_leads"].iloc[split:].to_numpy()
        + 0.15 * (model_data["inquiries"].iloc[split:].to_numpy() * model_data["rolling_7d_match_rate"].iloc[split:].to_numpy())
    )
    mae = float(np.mean(np.abs(predictions - y[split:])))
    naive = float(np.mean(np.abs(model_data["qualified_leads"].iloc[split:].to_numpy() - y[split:])))
    return {
        "holdout_rows": int(len(y) - split),
        "next_day_qualified_lead_mae": round(mae, 2),
        "naive_same_day_mae": round(naive, 2),
        "mae_improvement_vs_naive": round((naive - mae) / naive, 4) if naive else 0,
    }


def build_recommendations(segment: pd.DataFrame, anomalies: pd.DataFrame) -> pd.DataFrame:
    top_segments = segment.head(8).copy()
    top_segments["recommendation"] = top_segments.apply(
        lambda row: (
            f"Increase test budget for {row['vertical']} / {row['channel']} / {row['segment']} "
            f"while monitoring CPQL at ${row['cpql_usd']:.2f} and match rate at {row['match_rate']:.1%}."
        ),
        axis=1,
    )
    anomaly_partners = anomalies.groupby(["partner", "channel"], as_index=False).agg(
        days_flagged=("date", "nunique"),
        exposure_usd=("estimated_exposure_usd", "sum"),
    ).sort_values("exposure_usd", ascending=False).head(4)
    anomaly_partners["recommendation"] = anomaly_partners.apply(
        lambda row: (
            f"Route {row['partner']} {row['channel']} traffic through duplicate and invalid-click review "
            f"before payout release; estimated exposure is ${row['exposure_usd']:,.0f}."
        ),
        axis=1,
    )
    recommendation_rows = []
    for _, row in top_segments.iterrows():
        recommendation_rows.append(
            {
                "priority": "Growth",
                "entity": f"{row['vertical']} | {row['channel']} | {row['segment']}",
                "evidence_metric": f"{row['segment_lift_vs_channel']:.1%} match lift; {row['cpql_advantage_vs_market']:.1%} CPQL advantage",
                "recommendation": row["recommendation"],
            }
        )
    for _, row in anomaly_partners.iterrows():
        recommendation_rows.append(
            {
                "priority": "Traffic quality",
                "entity": f"{row['partner']} | {row['channel']}",
                "evidence_metric": f"{int(row['days_flagged'])} days flagged; ${row['exposure_usd']:,.0f} exposure",
                "recommendation": row["recommendation"],
            }
        )
    return pd.DataFrame(recommendation_rows)


def render_images(performance: pd.DataFrame, segment: pd.DataFrame, anomalies: pd.DataFrame) -> None:
    IMAGE_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    plt.style.use("seaborn-v0_8-whitegrid")

    channel = performance.groupby("channel", as_index=False).agg(
        spend_usd=("spend_usd", "sum"),
        revenue=("estimated_revenue_usd", "sum"),
        qualified_leads=("qualified_leads", "sum"),
        inquiries=("inquiries", "sum"),
    )
    channel["roas"] = channel["revenue"] / channel["spend_usd"]
    channel["cpql_usd"] = channel["spend_usd"] / channel["qualified_leads"]
    channel["match_rate"] = channel["qualified_leads"] / channel["inquiries"]

    fig, axes = plt.subplots(1, 3, figsize=(15, 4.6))
    axes[0].bar(channel["channel"], channel["roas"], color=["#2E7D6B", "#4F6FAD", "#C06C52", "#8A6BBE"])
    axes[0].set_title("ROAS by Acquisition Channel")
    axes[0].set_ylabel("Revenue per spend dollar")
    axes[0].tick_params(axis="x", rotation=25)
    axes[1].bar(channel["channel"], channel["cpql_usd"], color="#5C6F82")
    axes[1].set_title("Cost per Qualified Lead")
    axes[1].set_ylabel("USD")
    axes[1].tick_params(axis="x", rotation=25)
    best_segments = segment.head(6)
    axes[2].barh(best_segments["vertical"] + " / " + best_segments["segment"], best_segments["opportunity_score"], color="#B85C38")
    axes[2].invert_yaxis()
    axes[2].set_title("Top Segment Opportunity Scores")
    fig.tight_layout()
    fig.savefig(IMAGE_DIR / "marketplace_yield_overview.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    top_anomalies = anomalies.groupby(["partner", "anomaly_flags"], as_index=False).agg(
        exposure=("estimated_exposure_usd", "sum"),
        days=("date", "nunique"),
    ).sort_values("exposure", ascending=False).head(10)
    fig, ax = plt.subplots(figsize=(12, 5.5))
    labels = top_anomalies["partner"] + "\n" + top_anomalies["anomaly_flags"].str.slice(0, 34)
    ax.bar(labels, top_anomalies["exposure"], color="#A34054")
    ax.set_title("Anomaly Watchlist by Estimated Spend Exposure")
    ax.set_ylabel("Estimated exposure (USD)")
    ax.tick_params(axis="x", rotation=35)
    for i, value in enumerate(top_anomalies["exposure"]):
        ax.text(i, value, f"${value/1000:.1f}k", ha="center", va="bottom", fontsize=8)
    fig.tight_layout()
    fig.savefig(IMAGE_DIR / "anomaly_watchlist.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 6.2))
    colors = np.where(segment["cpql_advantage_vs_market"] > 0, "#2E7D6B", "#C06C52")
    sizes = np.clip(segment["qualified_leads"] / 12, 30, 420)
    ax.scatter(segment["cpql_usd"], segment["match_rate"], s=sizes, c=colors, alpha=0.78, edgecolors="white", linewidths=0.8)
    for _, row in segment.head(7).iterrows():
        ax.annotate(
            f"{row['vertical'].split()[0]}\n{row['segment'].split()[0]}",
            (row["cpql_usd"], row["match_rate"]),
            fontsize=8,
            xytext=(4, 4),
            textcoords="offset points",
        )
    ax.set_title("Segment Opportunity Matrix")
    ax.set_xlabel("Cost per qualified lead (USD)")
    ax.set_ylabel("Visitor-to-client match rate")
    ax.text(
        0.02,
        0.02,
        "Green points beat market CPQL; point size reflects qualified lead volume.",
        transform=ax.transAxes,
        fontsize=9,
        color="#415466",
    )
    fig.tight_layout()
    fig.savefig(IMAGE_DIR / "segment_opportunity_matrix.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    spend, sessions, leads, quality, benchmarks = load_data()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    performance = summarize_performance(spend, leads, sessions)
    segment = segment_scorecard(spend, leads, sessions, benchmarks)
    anomalies = detect_anomalies(spend, leads, quality)
    prediction = predictive_baseline(leads, sessions, spend)
    recommendations = build_recommendations(segment, anomalies)

    performance.to_csv(OUTPUT_DIR / "campaign_performance_scorecard.csv", index=False)
    segment.to_csv(OUTPUT_DIR / "segment_opportunity_scorecard.csv", index=False)
    anomalies.to_csv(OUTPUT_DIR / "traffic_quality_anomaly_watchlist.csv", index=False)
    recommendations.to_csv(OUTPUT_DIR / "recommendation_backlog.csv", index=False)

    executive_metrics = {
        "source_rows": {
            file_path.name: sum(1 for _ in file_path.open()) - 1
            for file_path in sorted(DATA_DIR.glob("*.csv"))
        },
        "total_source_rows": int(sum(sum(1 for _ in file_path.open()) - 1 for file_path in DATA_DIR.glob("*.csv"))),
        "total_spend_usd": round(float(spend["spend_usd"].sum()), 2),
        "total_estimated_revenue_usd": round(float(leads["estimated_revenue_usd"].sum()), 2),
        "overall_roas": round(float(leads["estimated_revenue_usd"].sum() / spend["spend_usd"].sum()), 3),
        "qualified_leads": int(leads["qualified_leads"].sum()),
        "overall_match_rate": round(float(leads["qualified_leads"].sum() / leads["inquiries"].sum()), 4),
        "anomaly_days": int(anomalies[["date", "campaign_id"]].drop_duplicates().shape[0]),
        "estimated_anomaly_exposure_usd": round(float(anomalies["estimated_exposure_usd"].sum()), 2),
        "top_growth_segment": segment.iloc[0][["vertical", "channel", "segment"]].to_dict(),
        "top_growth_segment_match_lift": round(float(segment.iloc[0]["segment_lift_vs_channel"]), 4),
        "predictive_baseline": prediction,
    }
    (OUTPUT_DIR / "executive_metrics.json").write_text(json.dumps(executive_metrics, indent=2) + "\n")

    render_images(performance, segment, anomalies)
    print(json.dumps(executive_metrics, indent=2))


if __name__ == "__main__":
    main()
