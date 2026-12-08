# V41 — TradingView chart/source image association fix

- Fixed old chart image reuse after Clean Dashboard: IDs can be reused, but images were left on disk under `news_{event_id}_tradingview_chart.png`.
- TradingView drafts now capture a fresh chart from the exact source URL; they never reuse event-ID-only screenshots.
- New chart screenshot filenames include a SHA-256 digest of the original TradingView idea URL, preventing different posts with reused IDs from sharing the same filename.
- Existing conservative Play-button removal remains unchanged.
- Other settings and workflows are unchanged.

If the correct chart cannot be captured, Chart Analysis Only fails closed rather than attaching an unrelated cached chart. Already published posts are not retroactively changed.
