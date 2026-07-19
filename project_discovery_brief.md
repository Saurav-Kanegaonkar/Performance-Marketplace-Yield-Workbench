# Project Discovery Brief

## Project Discovery Summary

QuinStreet describes a decentralized online marketplace that matches searchers and consumers with brands, then improves digital marketing campaign performance through analysis, visualization, predictive analysis, segmentation, competitive analysis, abnormality detection, and automation. The project therefore needs to show campaign economics and data-quality judgment together, not a generic marketing dashboard.

## JD Pain Point

The central pain point is deciding which traffic, campaign, and consumer segments deserve more investment when raw clicks may not translate into qualified leads or customers. The analyst must also spot abnormal traffic patterns early enough to protect campaign performance and stakeholder trust.

## Stakeholder Workflow

Primary stakeholders are campaign managers, marketplace operations, business leaders, BI users, and traffic-quality reviewers. They need a recurring workflow that:

- reconciles spend, session, lead, quality, and competitive benchmark data;
- ranks growth opportunities by match quality and CPQL advantage;
- separates traffic-quality exceptions from growth opportunities;
- generates evidence-backed recommendations;
- provides reproducible checks for BI reporting and automation.

## Decision Supported

The workbench supports weekly budget and partner-routing decisions:

- scale segments with high visitor-to-client match rate, attractive CPQL, and enough qualified-lead volume;
- investigate partner/channel combinations with match-rate drops, CPQL spikes, invalid-click lift, duplicate pressure, or bot-score pressure;
- use a transparent forecast baseline for pacing expectations.

## Data-Generating Process

The synthetic data generator creates daily campaign spend, consumer sessions, lead outcomes, partner-quality observations, and weekly competitive benchmarks. It models four verticals, four acquisition channels, three intent segments, six partners, eight markets, and controlled anomaly windows.

## Public Or Synthetic Data Choice

Synthetic data is the strongest choice because proprietary marketplace matching, publisher quality, advertiser qualification, payout, and campaign performance data are not realistically public. Public ad data would show spend or clicks without the marketplace-specific visitor-to-client match and partner-quality mechanics that matter for this role.

## Assumptions

- Qualified leads are a better optimization target than raw clicks.
- Visitor-to-client match rate is an observable marketplace health metric.
- CPQL and ROAS need to be interpreted alongside segment lift and partner quality.
- Competitive benchmarks are directional planning inputs, not ground truth.
- Abnormality detection should feed operating review before it feeds automation.

## Artifact Alternatives Considered

A polished web dashboard was considered, but a file-first SQL/Python analytics workbench is stronger for this JD because the job emphasizes enterprise datasets, SQL, Python/R, analytical tools, automation, abnormality detection, and communication of actionable plans. A Tableau-like dashboard screenshot alone would hide too much of the metric logic and data reconciliation.

A written-only decision memo was also considered, but it would not demonstrate enough hands-on SQL/Python data handling. A predictive model-only artifact was rejected because the JD mentions predictive analysis as one method, not the whole role.

## Why The Selected Format Is Stronger

The selected workbench exposes the full analysis path: source-style tables, data dictionary, SQL checks, Python scripts, generated outputs, evidence images, executive findings, and recommendations. It can be inspected like a real analyst project and explained in business terms.
