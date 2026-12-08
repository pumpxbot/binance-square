# V46 — TradingView crypto market classification fix

- Reject explicit non-crypto market subjects in TradingView idea titles (Gold, XAU, GC, S&P 500, ES, indices, oil, etc.) before AI scoring/draft generation.
- Match explicit crypto cashtags, coin names, tickers and crypto trading pairs (BTCUSD, ETHBTC, BTC1!).
- Do not treat ordinary English words such as NEAR and ROSE in a chart idea's prose as ticker evidence.
- TradingView /chart/ URLs contain idea IDs, not exchange symbols; use title and slug as textual evidence only.
- No change to Playwright screenshot, Play overlay removal, Smart Sleep, AI, or publishing workflow.
