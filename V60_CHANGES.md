# V60 — Opportunity Alerts: coverage, variety, opt-in publishing

- Kraken fallback includes liquid USD and USDT spot markets, ranked by approximate 24h quote turnover and deduplicated by underlying asset. Symbols preserve actual quote asset; provider may still offer fewer than 100 eligible assets.
- New opportunities get varied English trader-style layouts, one relevant emoji, 2–3 relevant hashtags, paragraph spacing, and explicit caveat that targets are risk multiples rather than independently validated chart levels.
- Each opportunity has an independent Auto-publish checkbox (off by default, saved in SQLite). Enabled, unexpired WATCH opportunities are queued for Square posting when the bot is running, official scripts and key are configured, and the existing cooldown permits. Failed or ambiguous attempts require manual review and are not retried automatically.
- Auto-post uses existing Square publishing lock, draft-id allocation, posting logs and Smart Sleep. Normal news auto-worker excludes opportunity drafts to avoid duplicate posting.
- Short directional signals on spot markets remain scenarios, not executable spot short orders.
