# V44 — TradingView Feed Deduplication and Freshness Diagnostics

- Freshness checks the configured moving time window only, including posts published before bot Start.
- TradingView and RSS no longer skip the initial feed batch.
- Persistent SQLite filtered_feed_seen keyed by source and canonical URL avoids processing the same URL on every poll or after Smart Sleep / restart. Existing events and published history remain intact.
- Filtered Feeds CSV includes published_at and age_minutes when the feed was rejected during ingestion.
- Duplicate fetches increment the diagnostics counter but are not repeated in Filtered Feeds.
- AI scoring, chart screenshot/play removal, publishing, Smart Sleep, and other settings unchanged.

Note: previously rejected URLs are not reconsidered automatically when settings change; use a new URL or reset the seen table intentionally if reprocessing is desired.
