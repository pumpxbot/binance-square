# V40 — Sliding Freshness and No Baseline Loss

- Freshness uses the saved `max_news_age_minutes` as a rolling window relative to the current UTC time, including posts published shortly before Start and posts published during Smart Sleep.
- TradingView and ordinary RSS process their first fetch immediately; neither discards a baseline batch.
- Smart Sleep wake no longer resets the monitoring start timestamp or source baselines. Current-cycle filtered logs/diagnostics still clear on wake as before.
- Added a persistent `feed_seen` UID table so a chart already admitted as a candidate is not scored again after a successful post clears transient events. Existing event UIDs are migrated on startup.
- No changes to AI prompts, scoring threshold, screenshot capture, auto-publish, sleep duration, or scan intervals.
- Note: previously rejected pre-filter feeds may be rechecked; persistent dedup applies to candidates admitted to events.
