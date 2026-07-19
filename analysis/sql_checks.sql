-- SQL checks for a warehouse implementation of Performance Marketplace Yield Workbench.
-- These queries assume the CSV files have been loaded into tables with matching names.

-- 1. Source row-count expectations.
SELECT 'campaign_spend' AS table_name, COUNT(*) AS row_count FROM campaign_spend
UNION ALL
SELECT 'consumer_sessions', COUNT(*) FROM consumer_sessions
UNION ALL
SELECT 'lead_outcomes', COUNT(*) FROM lead_outcomes
UNION ALL
SELECT 'partner_quality_events', COUNT(*) FROM partner_quality_events
UNION ALL
SELECT 'competitive_benchmarks', COUNT(*) FROM competitive_benchmarks;

-- 2. Campaign spend should be unique at the date/campaign grain.
SELECT date, campaign_id, COUNT(*) AS rows_at_grain
FROM campaign_spend
GROUP BY date, campaign_id
HAVING COUNT(*) > 1;

-- 3. Lead outcomes should be unique at date/campaign/segment grain.
SELECT date, campaign_id, segment, COUNT(*) AS rows_at_grain
FROM lead_outcomes
GROUP BY date, campaign_id, segment
HAVING COUNT(*) > 1;

-- 4. Every lead outcome should have a matching spend row.
SELECT l.date, l.campaign_id, COUNT(*) AS orphan_rows
FROM lead_outcomes l
LEFT JOIN campaign_spend s
  ON l.date = s.date
 AND l.campaign_id = s.campaign_id
WHERE s.campaign_id IS NULL
GROUP BY l.date, l.campaign_id;

-- 5. Metric bounds for match rates and quality scores.
SELECT *
FROM lead_outcomes
WHERE visitor_to_client_match_rate < 0
   OR visitor_to_client_match_rate > 1
   OR qualified_leads > inquiries;

SELECT *
FROM partner_quality_events
WHERE duplicate_lead_rate < 0
   OR duplicate_lead_rate > 1
   OR bot_score < 0
   OR bot_score > 1
   OR publisher_quality_score < 0
   OR publisher_quality_score > 1;

-- 6. Campaign-level yield calculation.
SELECT
  s.campaign_id,
  s.vertical,
  s.channel,
  s.partner,
  SUM(s.spend_usd) AS spend_usd,
  SUM(l.qualified_leads) AS qualified_leads,
  SUM(l.estimated_revenue_usd) AS estimated_revenue_usd,
  SUM(l.qualified_leads) * 1.0 / NULLIF(SUM(l.inquiries), 0) AS match_rate,
  SUM(s.spend_usd) * 1.0 / NULLIF(SUM(l.qualified_leads), 0) AS cpql_usd,
  SUM(l.estimated_revenue_usd) * 1.0 / NULLIF(SUM(s.spend_usd), 0) AS roas
FROM campaign_spend s
JOIN lead_outcomes l
  ON s.date = l.date
 AND s.campaign_id = l.campaign_id
GROUP BY s.campaign_id, s.vertical, s.channel, s.partner
ORDER BY roas DESC;

-- 7. Partner quality concentration for abnormal traffic review.
SELECT
  partner,
  channel,
  COUNT(*) AS observed_days,
  AVG(duplicate_lead_rate) AS avg_duplicate_rate,
  AVG(bot_score) AS avg_bot_score,
  SUM(invalid_clicks) * 1.0 / NULLIF(SUM(raw_clicks), 0) AS invalid_click_rate
FROM partner_quality_events
GROUP BY partner, channel
HAVING AVG(duplicate_lead_rate) > 0.025
    OR AVG(bot_score) > 0.04
    OR SUM(invalid_clicks) * 1.0 / NULLIF(SUM(raw_clicks), 0) > 0.055
ORDER BY invalid_click_rate DESC;

-- 8. Segment opportunity readout for BI/reporting consumption.
WITH segment_metrics AS (
  SELECT
    l.vertical,
    l.channel,
    l.segment,
    SUM(c.sessions) AS sessions,
    SUM(l.inquiries) AS inquiries,
    SUM(l.qualified_leads) AS qualified_leads,
    SUM(l.estimated_revenue_usd) AS revenue,
    SUM(l.qualified_leads) * 1.0 / NULLIF(SUM(l.inquiries), 0) AS match_rate
  FROM lead_outcomes l
  JOIN consumer_sessions c
    ON l.date = c.date
   AND l.campaign_id = c.campaign_id
   AND l.segment = c.segment
  GROUP BY l.vertical, l.channel, l.segment
)
SELECT *
FROM segment_metrics
ORDER BY match_rate DESC, qualified_leads DESC;
