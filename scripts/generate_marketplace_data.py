"""Generate deterministic source-style marketplace performance data.

The synthetic tables mimic the grain a senior analyst would reconcile for a
performance marketing marketplace: spend, consumer sessions, lead outcomes,
partner traffic quality, and competitive benchmarks.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"


def sigmoid(value: float) -> float:
    return 1 / (1 + np.exp(-value))


def main() -> None:
    rng = np.random.default_rng(20260719)
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    dates = pd.date_range("2026-01-05", periods=120, freq="D")
    verticals = ["Insurance", "Telecom", "Personal Finance", "Home Services"]
    channels = ["Paid Search", "SEO Partner", "Display Retargeting", "Marketplace Native"]
    segments = ["High Intent", "Comparison Shopper", "Research Mode"]
    partners = ["NorthBridge Media", "CivicSearch", "QuoteHarbor", "SignalPeak", "MetroIntent", "BlueCedar"]
    markets = ["CA", "TX", "FL", "NY", "OH", "GA", "AZ", "NC"]

    campaign_rows = []
    campaigns = []
    for i in range(18):
        vertical = verticals[i % len(verticals)]
        channel = channels[(i * 2 + i // 4) % len(channels)]
        partner = partners[(i * 3 + 1) % len(partners)]
        campaign = {
            "campaign_id": f"CMP-{1000 + i}",
            "campaign_name": f"{vertical} {channel} {i + 1}",
            "vertical": vertical,
            "channel": channel,
            "partner": partner,
            "target_market": markets[i % len(markets)],
        }
        campaigns.append(campaign)

    vertical_value = {
        "Insurance": 260,
        "Telecom": 160,
        "Personal Finance": 310,
        "Home Services": 190,
    }
    channel_cpc = {
        "Paid Search": 3.9,
        "SEO Partner": 2.1,
        "Display Retargeting": 1.35,
        "Marketplace Native": 2.8,
    }
    segment_intent = {
        "High Intent": 1.35,
        "Comparison Shopper": 1.0,
        "Research Mode": 0.68,
    }

    for day_index, day in enumerate(dates):
        seasonality = 1 + 0.10 * np.sin(day_index / 11) + 0.06 * np.cos(day_index / 23)
        for campaign in campaigns:
            channel = campaign["channel"]
            vertical = campaign["vertical"]
            base_budget = {
                "Insurance": 1150,
                "Telecom": 780,
                "Personal Finance": 980,
                "Home Services": 690,
            }[vertical]
            growth = 1 + 0.0015 * day_index
            spend = max(150, rng.normal(base_budget * seasonality * growth, base_budget * 0.13))
            if campaign["campaign_id"] in {"CMP-1004", "CMP-1011"} and 70 <= day_index <= 88:
                spend *= 1.22
            cpc = max(0.65, rng.normal(channel_cpc[channel], 0.28))
            clicks = max(15, int(spend / cpc * rng.normal(1.0, 0.07)))
            impressions = int(clicks / rng.uniform(0.025, 0.115))
            campaign_rows.append(
                {
                    "date": day.date().isoformat(),
                    "campaign_id": campaign["campaign_id"],
                    "campaign_name": campaign["campaign_name"],
                    "vertical": vertical,
                    "channel": channel,
                    "partner": campaign["partner"],
                    "target_market": campaign["target_market"],
                    "spend_usd": round(spend, 2),
                    "impressions": impressions,
                    "clicks": clicks,
                    "avg_cpc_usd": round(spend / clicks, 2),
                }
            )

    spend_df = pd.DataFrame(campaign_rows)
    spend_df.to_csv(DATA_DIR / "campaign_spend.csv", index=False)

    session_rows = []
    lead_rows = []
    quality_rows = []

    partner_quality_base = {
        "NorthBridge Media": 0.93,
        "CivicSearch": 0.86,
        "QuoteHarbor": 0.91,
        "SignalPeak": 0.82,
        "MetroIntent": 0.88,
        "BlueCedar": 0.94,
    }

    for spend_row in spend_df.itertuples(index=False):
        day = pd.Timestamp(spend_row.date)
        day_index = int((day - dates[0]).days)
        campaign_bias = int(spend_row.campaign_id.split("-")[1]) - 1000
        traffic_quality = partner_quality_base[spend_row.partner]
        if spend_row.partner == "SignalPeak" and 76 <= day_index <= 92:
            traffic_quality -= 0.18
        if spend_row.channel == "Display Retargeting" and 40 <= day_index <= 54:
            traffic_quality -= 0.07

        duplicate_rate = max(0.002, rng.normal(0.012, 0.004))
        bot_score = max(0.001, rng.normal(0.021, 0.008))
        if spend_row.partner == "SignalPeak" and 76 <= day_index <= 92:
            duplicate_rate += 0.039
            bot_score += 0.073

        invalid_clicks = int(spend_row.clicks * min(0.19, bot_score + duplicate_rate * 0.45))
        quality_rows.append(
            {
                "date": spend_row.date,
                "campaign_id": spend_row.campaign_id,
                "partner": spend_row.partner,
                "channel": spend_row.channel,
                "raw_clicks": spend_row.clicks,
                "invalid_clicks": invalid_clicks,
                "duplicate_lead_rate": round(duplicate_rate, 4),
                "bot_score": round(bot_score, 4),
                "publisher_quality_score": round(max(0.55, traffic_quality - bot_score * 0.25), 4),
            }
        )

        segment_weights = rng.dirichlet([3.3, 2.4, 1.4])
        for segment, weight in zip(segments, segment_weights):
            sessions = max(10, int(spend_row.clicks * weight * rng.normal(1.03, 0.04)))
            base_inquiry = {
                "Paid Search": 0.145,
                "SEO Partner": 0.126,
                "Display Retargeting": 0.072,
                "Marketplace Native": 0.118,
            }[spend_row.channel]
            vertical_adjustment = {
                "Insurance": 0.015,
                "Telecom": -0.008,
                "Personal Finance": 0.009,
                "Home Services": -0.004,
            }[spend_row.vertical]
            inquiry_rate = max(
                0.025,
                base_inquiry
                * segment_intent[segment]
                * traffic_quality
                + vertical_adjustment
                + rng.normal(0, 0.006),
            )
            inquiries = rng.binomial(sessions, min(0.38, inquiry_rate))

            match_logit = -0.45 + 1.05 * (traffic_quality - 0.82) + 0.55 * (segment_intent[segment] - 1)
            match_rate = min(0.82, max(0.22, sigmoid(match_logit) + rng.normal(0, 0.025)))
            if spend_row.vertical == "Personal Finance" and segment == "High Intent":
                match_rate += 0.045
            if spend_row.partner == "SignalPeak" and 76 <= day_index <= 92:
                match_rate -= 0.105
            qualified_leads = rng.binomial(max(0, inquiries), min(0.88, max(0.08, match_rate)))

            customer_rate = {
                "Insurance": 0.30,
                "Telecom": 0.24,
                "Personal Finance": 0.21,
                "Home Services": 0.27,
            }[spend_row.vertical] * segment_intent[segment] * traffic_quality
            customers = rng.binomial(max(0, qualified_leads), min(0.61, max(0.05, customer_rate)))
            revenue = customers * vertical_value[spend_row.vertical] * rng.normal(1.0, 0.12)

            competition_index = min(
                1.0,
                max(
                    0.1,
                    0.42
                    + 0.08 * channels.index(spend_row.channel)
                    + 0.05 * np.sin((day_index + campaign_bias) / 17)
                    + rng.normal(0, 0.04),
                ),
            )

            session_rows.append(
                {
                    "date": spend_row.date,
                    "campaign_id": spend_row.campaign_id,
                    "vertical": spend_row.vertical,
                    "channel": spend_row.channel,
                    "segment": segment,
                    "market": spend_row.target_market,
                    "sessions": sessions,
                    "search_intent_score": round(min(1.0, max(0.1, 0.58 * segment_intent[segment] + rng.normal(0, 0.05))), 4),
                    "competition_index": round(competition_index, 4),
                }
            )
            lead_rows.append(
                {
                    "date": spend_row.date,
                    "campaign_id": spend_row.campaign_id,
                    "vertical": spend_row.vertical,
                    "channel": spend_row.channel,
                    "partner": spend_row.partner,
                    "segment": segment,
                    "inquiries": inquiries,
                    "qualified_leads": qualified_leads,
                    "customers": customers,
                    "estimated_revenue_usd": round(max(0, revenue), 2),
                    "visitor_to_client_match_rate": round(qualified_leads / inquiries, 4) if inquiries else 0,
                }
            )

    pd.DataFrame(session_rows).to_csv(DATA_DIR / "consumer_sessions.csv", index=False)
    pd.DataFrame(lead_rows).to_csv(DATA_DIR / "lead_outcomes.csv", index=False)
    pd.DataFrame(quality_rows).to_csv(DATA_DIR / "partner_quality_events.csv", index=False)

    benchmark_rows = []
    for week_start in pd.date_range(dates[0], dates[-1], freq="W-MON"):
        for vertical in verticals:
            for channel in channels:
                base_cpql = {
                    "Insurance": 45,
                    "Telecom": 32,
                    "Personal Finance": 58,
                    "Home Services": 39,
                }[vertical] * {"Paid Search": 1.10, "SEO Partner": 0.88, "Display Retargeting": 0.72, "Marketplace Native": 0.98}[channel]
                benchmark_rows.append(
                    {
                        "week_start": week_start.date().isoformat(),
                        "vertical": vertical,
                        "channel": channel,
                        "market_cpql_usd": round(rng.normal(base_cpql, base_cpql * 0.08), 2),
                        "market_match_rate": round(rng.normal(0.48, 0.045), 4),
                        "competitor_pressure_index": round(rng.uniform(0.35, 0.82), 4),
                    }
                )
    pd.DataFrame(benchmark_rows).to_csv(DATA_DIR / "competitive_benchmarks.csv", index=False)

    print("Generated source tables:")
    for file_path in sorted(DATA_DIR.glob("*.csv")):
        rows = sum(1 for _ in file_path.open()) - 1
        print(f"- {file_path.relative_to(ROOT)}: {rows:,} rows")


if __name__ == "__main__":
    main()
