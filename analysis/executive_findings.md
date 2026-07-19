# Executive Findings

## Summary

The workbench reconciles 17,568 synthetic source rows across spend, sessions, lead outcomes, partner quality, and competitive benchmarks. The modeled marketplace produced $2.15M in spend, $2.88M in estimated revenue, 45,822 qualified leads, 42.96% visitor-to-client match rate, and 1.342 ROAS.

The main operating signal is that growth and quality cannot be managed from click volume alone. The strongest recommendations combine segment lift, CPQL advantage, lead volume, and anomaly review.

## Finding 1: Personal Finance High-Intent Traffic Is The Clearest Scale Candidate

Personal Finance / SEO Partner / High Intent ranks first in the segment opportunity scorecard. It has:

- 48.9% visitor-to-client match rate.
- $25.76 CPQL.
- 6.7 percentage points of match-rate lift versus its channel baseline.
- 50.5% CPQL advantage versus market benchmark.

Recommended action: increase test budget in controlled increments and set stop-loss guardrails around CPQL and match rate before expanding to lower-intent segments.

## Finding 2: CPQL Spikes And Match-Rate Drops Create A Real Quality Queue

The anomaly detector flags 379 campaign-days and $217.6K in estimated exposure. The highest-exposure rows combine match-rate drops with CPQL spikes, which suggests spend can look active while lead quality decays.

Recommended action: require partner/channel review when a campaign simultaneously trips match-rate drop and CPQL spike thresholds. Pair that review with duplicate and invalid-click checks before payout release.

## Finding 3: Segment Lift Should Be A Weekly Decision Input

The top eight growth recommendations are all high-intent segment plays. That does not mean the marketplace should over-index on high intent forever; it means the weekly budget process should explicitly compare high-intent lift against competitor pressure and market CPQL.

Recommended action: maintain a weekly segment opportunity queue and re-rank after each budget change. Scale only while the CPQL advantage and match-rate lift remain visible.

## Finding 4: A Simple Forecast Improves Planning But Should Not Automate Bidding

The rolling forecast baseline produced a 6.27 next-day qualified-lead MAE on 472 holdout rows, compared with 7.10 for a same-day naive baseline. That is an 11.7% improvement.

Recommended action: use this as a pacing and staffing baseline. Do not use it for automated spend decisions until partner-quality features, attribution policy, and advertiser-specific qualification rules are added.

## Caveats

This analysis uses synthetic data. It does not make claims about real campaign performance, QuinStreet results, publisher behavior, advertiser payouts, or marketplace revenue. The value is in the reproducible analytical workflow and decision structure.
