# Analysis Plan

## Business Question

Which campaign, channel, segment, and partner combinations should a performance marketplace scale, monitor, or pause when the operating goal is qualified lead yield rather than raw click volume?

## Stakeholder Workflow

The intended user is a senior analyst supporting campaign managers, marketplace operations, BI stakeholders, and partner-quality reviewers. The weekly workflow is:

1. Reconcile spend, session, lead, partner-quality, and benchmark sources.
2. Identify segments with high visitor-to-client match rate and CPQL advantage.
3. Flag abnormal traffic patterns before spend increases or payout release.
4. Produce an action queue that separates growth recommendations from quality controls.
5. Re-run the same checks after budget or partner-routing changes.

## Metrics

- CTR: clicks divided by impressions.
- Inquiry rate: inquiries divided by sessions.
- Visitor-to-client match rate: qualified leads divided by inquiries.
- CPQL: spend divided by qualified leads.
- ROAS: estimated revenue divided by spend.
- Segment lift: segment match rate minus channel baseline match rate.
- CPQL advantage: market CPQL minus observed CPQL, divided by market CPQL.
- Anomaly exposure: spend and invalid-click weighted estimate attached to abnormal campaign-days.
- Forecast MAE: mean absolute error for next-day qualified-lead prediction.

## EDA Coverage Checklist

- Row-count and key-grain checks across all source-style tables.
- Distribution review for spend, clicks, inquiries, qualified leads, CPQL, ROAS, match rate, invalid-click rate, duplicate rate, and bot score.
- Segment comparison by vertical, channel, and intent group.
- Partner-quality comparison by partner and channel.
- Outlier review for CPQL spikes, match-rate drops, invalid-click lift, duplicate pressure, and bot-score pressure.
- Competitive comparison against market CPQL and market match-rate benchmarks.
- Holdout evaluation for a transparent next-day qualified-lead forecast baseline.

## Method

The Python analysis joins source tables at compatible grains, allocates campaign spend to segment rows by session share, computes channel and segment baselines, compares CPQL against weekly competitive benchmarks, and flags anomalies using rolling 14-day baselines.

The forecast section uses a transparent weighted rolling estimate. It is intentionally explainable: current qualified leads, seven-day qualified-lead trend, and seven-day match behavior generate a next-day qualified-lead baseline, then a time-based holdout compares it against a same-day naive baseline.

## Success Criteria

The workbench is successful if it gives a campaign stakeholder:

- a short list of segments worth controlled scale tests;
- a separate list of partner/campaign exceptions needing quality review;
- defensible definitions for each metric;
- reproducible commands and SQL checks for review;
- caveats that separate synthetic project evidence from production claims.
