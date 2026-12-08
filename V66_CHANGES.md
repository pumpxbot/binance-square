# V66 — Branded Opportunities + Paper Trade Tracker

- Uses the user's supplied portrait for opportunity image branding. The candlesticks remain real exchange data (from existing chart provider); price labels are computed by the scanner.
- Paper tracker starts ONLY after a Binance Square post is confirmed, including manual publishing.
- Observed live ticker snapshots (about every 60 seconds) track TP1/TP2/TP3 and stop loss. This is **not an executed trade**; targets reached between polls can be missed. No leverage or profit claims.
- Consolidated updates: if TP1 and TP2 have both been observed before an update is sent, draft becomes "TP1 + TP2 reached". TP3 similarly consolidates. Updates have branded images and are drafts by default.
- Auto publish for paper updates has its own ON/OFF and Min/Max sleep controls; a global Square publication lock and cooldown still serialize all post types.
- Tracker summary, status, last observed price, errors and recent TP/SL events appear on Overview and Opportunity Alerts.
- News and Chart scanners retain their existing behavior.

## Important limitations / first deployment

- Test with Paper Auto Publish OFF first. Live Railway and Square posting were NOT tested here.
- Exchange public tickers may be unavailable or delayed on Railway; errors are logged and no fictitious price is generated.
- This is observed-price tracking, not historical tick-by-tick backtesting. If price touches TP and SL between checks, the order cannot be verified. Do not claim an actual fill.
- Keep Railway persistent DATA_DIR storage, otherwise paper trade state may be lost on redeploy.
- Publishing one post still clears transient drafts from the existing application; tracker recreates pending updates when necessary, but avoid concurrent manual publishing while testing.
- Existing Square attachment method depends on the installed Binance Square image script and may fail independently of image generation.
