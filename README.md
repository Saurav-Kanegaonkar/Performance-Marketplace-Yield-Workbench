## Motivation

Performance marketplaces succeed when they can match high-intent consumers to the right advertisers at an acceptable media cost. The hard part is not a single campaign metric; it is reconciling spend, search behavior, lead quality, partner traffic signals, and competitive pressure quickly enough to decide where to scale, where to pause, and where to investigate abnormal traffic.

This project builds an analyst workbench for that decision loop. It models the kind of decentralized online marketplace where searchers generate inquiries, partners supply traffic, campaigns spend across channels, and brands care about qualified leads rather than raw volume.

## What This Project Is

Performance Marketplace Yield Workbench is a reproducible SQL/Python analytics project for campaign yield, visitor-to-client match quality, segment-level lift, competitive CPQL comparison, anomaly detection, and simple next-day qualified-lead forecasting.

The project is intentionally file-first and inspectable: source-style CSVs live in `data/`, reproducible scripts live in `scripts/`, SQL checks live in `analysis/sql_checks.sql`, and generated scorecards plus evidence images live in `analysis/outputs/` and `docs/images/`.

## Why This Problem Matters

Optimizing performance marketing only on clicks can reward low-quality traffic. Optimizing only on cost can starve high-intent segments that produce valuable customers. A useful analyst system needs to connect acquisition economics to qualified inquiry quality and make abnormality detection part of the operating workflow before spend or payout decisions are locked.

## Data Or Evidence Used

The data is deterministic synthetic data designed to represent proprietary marketplace tables that are rarely available publicly. It includes 17,568 total source rows across five source-style files:

- `campaign_spend.csv`: daily campaign spend, impressions, clicks, CPC, partner, channel, and vertical.
- `consumer_sessions.csv`: daily session volume, intent score, market, segment, and competitive pressure.
- `lead_outcomes.csv`: inquiries, qualified leads, customers, revenue, and visitor-to-client match rate.
- `partner_quality_events.csv`: invalid clicks, duplicate pressure, bot-score pressure, and publisher quality.
- `competitive_benchmarks.csv`: weekly market CPQL, market match rate, and competitor pressure by vertical and channel.

The synthetic choice is documented in [project_discovery_brief.md](project_discovery_brief.md) and [data_dictionary.md](data_dictionary.md).

## How The Project Works

1. `scripts/generate_marketplace_data.py` creates deterministic source tables for four verticals, four channels, three consumer intent segments, six traffic partners, and eight markets.
2. `scripts/analyze_marketplace_yield.py` joins the sources, builds campaign and segment scorecards, flags abnormal traffic conditions, creates a recommendation backlog, and renders evidence images.
3. `analysis/sql_checks.sql` provides warehouse-style QA checks for join coverage, row counts, metric bounds, duplicate keys, anomaly concentration, and reporting readiness.
4. `analysis/executive_findings.md` summarizes the operating implications and recommended actions.

## Outputs Or Views

### Marketplace Yield Overview

![Marketplace yield overview](docs/images/marketplace_yield_overview.png)

This view compares ROAS, cost per qualified lead, and the highest-scoring segment opportunities. It supports budget reallocation decisions where growth and quality both matter.

### Anomaly Watchlist

![Anomaly watchlist](docs/images/anomaly_watchlist.png)

This view ranks partner/campaign anomaly exposure from match-rate drops, CPQL spikes, invalid-click lift, duplicate pressure, and bot-score pressure. It supports traffic-quality review before scaling spend or releasing payouts.

### Segment Opportunity Matrix

![Segment opportunity matrix](docs/images/segment_opportunity_matrix.png)

This view plots cost per qualified lead against visitor-to-client match rate. Green points beat market CPQL, and point size represents qualified lead volume, making it easier to identify segments worth controlled budget tests.

## What The Analysis Says

The generated marketplace has $2.15M in modeled spend, $2.88M in estimated revenue, 45,822 qualified leads, and 1.342 overall ROAS.

Personal Finance high-intent segments are the clearest growth opportunity. The top segment, Personal Finance / SEO Partner / High Intent, shows a 48.9% match rate, $25.76 CPQL, 6.7 percentage points of match-rate lift versus its channel baseline, and a 50.5% CPQL advantage versus the market benchmark.

Traffic-quality review is not optional. The anomaly detector flags 379 campaign-days and $217.6K in estimated exposure. The most visible symptoms are match-rate drops paired with CPQL spikes, which is the pattern most likely to mislead a volume-only campaign review.

A transparent rolling forecast for next-day qualified leads beats a same-day naive baseline by 11.7% MAE on 472 holdout rows. The forecast is simple by design; it is a planning baseline, not a production bidding model.

## Recommendations

Increase controlled test budget for Personal Finance high-intent traffic across SEO Partner and Paid Search, but set guardrails on CPQL and visitor-to-client match rate before expanding beyond the initial segment.

Route partner/channel combinations with repeated match-rate drops and CPQL spikes into traffic-quality review before payout release or campaign expansion. This is especially important when invalid-click lift, duplicate pressure, or bot-score pressure appears at the same time.

Use the segment opportunity score as a weekly operating queue, not a permanent ranking. Re-score segments after spend changes because competitive pressure and partner quality can move faster than static benchmarks.

Treat the rolling next-day qualified-lead forecast as a staffing and pacing input. It is useful for expectation setting, but the next iteration should add richer lag features and explicit partner-quality inputs before it informs automated spend decisions.

## Repository Structure

```text
.
├── README.md
├── STATUS.md
├── data/
├── data_dictionary.md
├── analysis/
│   ├── analysis_plan.md
│   ├── executive_findings.md
│   ├── sql_checks.sql
│   └── outputs/
├── docs/images/
├── scripts/
│   ├── generate_marketplace_data.py
│   └── analyze_marketplace_yield.py
└── requirements.txt
```

## How To Run Or Inspect

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/generate_marketplace_data.py
python scripts/analyze_marketplace_yield.py
```

Open `analysis/outputs/recommendation_backlog.csv` for the action queue, `analysis/outputs/traffic_quality_anomaly_watchlist.csv` for exceptions, and `analysis/executive_findings.md` for the written readout.

## Caveats And Limitations

The data is synthetic and does not describe any real company campaign, advertiser, publisher, consumer, or financial result. The purpose is to make the analytical workflow inspectable.

The revenue, quality, and benchmark fields are modeled assumptions. A production version would need advertiser-side qualification definitions, attribution policy, payout rules, privacy constraints, and confirmed source-of-truth ownership.

The predictive baseline is intentionally transparent. It demonstrates forecast framing and holdout evaluation, but it is not an automated bidding, pricing, or matching model.
