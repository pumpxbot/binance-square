# V59 - Public market data fallback

- Opportunity Scanner now attempts Binance, Bybit, Kraken, then Coinbase public endpoints.
- Kraken: 24h-volume ranked active USDT markets; 1-hour OHLC candles normalized for existing strategy.
- Coinbase: active USD/USDT markets and 1-hour candles; Coinbase fallback is NOT top-volume ranked because its public product list does not include comparable volumes.
- No API key needed for these public endpoints. Network availability and market coverage depend on Railway deployment region.
- Existing opportunity watchlist, strategy, dashboard and review-only publishing are unchanged.
- Tested local provider fallback selection and candle normalization with mocked responses. Live Railway access is unverified.
