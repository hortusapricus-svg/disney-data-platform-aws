-- Most-watched titles
SELECT contentid, COUNT(*) AS total_views
FROM disney_analytics.playback_events
GROUP BY contentid ORDER BY total_views DESC LIMIT 10;

-- Most active profiles
SELECT profileid, COUNT(*) AS watch_events
FROM disney_analytics.playback_events
GROUP BY profileid ORDER BY watch_events DESC LIMIT 10;

-- Completion counts by content type
SELECT contenttype, COUNT(*) AS completed_events
FROM disney_analytics.playback_events
WHERE completed = true GROUP BY contenttype;

-- Average playback position (not necessarily actual watch duration)
SELECT contentid, ROUND(AVG(CAST(positionseconds AS double))/60.0, 2) AS avg_position_minutes
FROM disney_analytics.playback_events
GROUP BY contentid ORDER BY avg_position_minutes DESC;

-- Daily event counts; expects ISO-8601 timestamp strings
SELECT substr(watchedat, 1, 10) AS watch_date, COUNT(*) AS event_count
FROM disney_analytics.playback_events
GROUP BY substr(watchedat, 1, 10) ORDER BY watch_date;
