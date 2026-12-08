# V25 — Pre-AI Crypto Filter

- Added a local deterministic relevance gate in `analyze()` before event storage and AI scoring. No API calls or new dependencies.
- Ambiguous English words/tickers (DOGE, ROSE, LINK, NOT, OP, NEAR, etc.) require explicit project names or crypto-qualified mentions.
- Ordinary ticker mentions require recognizable crypto context, reducing off-topic news ingestion and AI token consumption.
- Existing AI prompts, scoring thresholds, publishing, Smart Sleep, Published Posts, and manual start remain unchanged.
- This is a conservative keyword filter, not a semantic classifier. It may reject some valid niche news and does not guarantee zero irrelevant matches.
- Existing rows in the database are not retroactively deleted; the filter applies to newly ingested events after deployment.
