# V28 TradingView + Clean Dashboard + Mode Visibility

- Optional TradingView public ideas RSS in Settings, runs only in Chart Analysis Only mode. Default feed `https://www.tradingview.com/feed/`, optional author filtering and supported `?u=` feeds. First snapshot skipped; later updates checked at RSS poll interval, not instant.
- Chart candidates must have an image and crypto analysis text. This is text/metadata filtering, NOT image recognition.
- `Clean Dashboard` requires bot stopped and all worker threads finished. Clears events, drafts, retries and temporary publish attempts. Preserves published archive, posting history, settings and API keys.
- Overview displays `CHART ANALYSIS ONLY` or `CRYPTO NEWS`, plus TradingView connection status.
- No change to manual start, Smart Sleep or published archive.
- Verify original image reuse rights before publishing third-party charts.
