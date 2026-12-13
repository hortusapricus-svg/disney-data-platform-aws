SELECT country, COUNT(*) AS account_count
FROM disney_analytics.accounts GROUP BY country ORDER BY account_count DESC;

SELECT status, COUNT(*) AS account_count
FROM disney_analytics.accounts GROUP BY status ORDER BY account_count DESC;

SELECT contenttype, COUNT_IF(completed = true) AS completed_events,
       COUNT(*) AS total_events,
       ROUND(100.0 * COUNT_IF(completed = true) / NULLIF(COUNT(*), 0), 2) AS completion_pct
FROM disney_analytics.playback_events GROUP BY contenttype;
