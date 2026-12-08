# V21 — Per-post decoration selection before rewriting

The application selects a stable style per news event using a SHA-256-based pseudo-random draw:
- 40%: both relevant emoji and hashtag
- 30%: emoji only
- 20%: hashtag only
- 10%: neither

The chosen style is appended to the editable writing prompt as a mandatory instruction, overriding older 75%/90% prompt guidance. Coin cashtags ($ETH etc.) do not count as hashtags.

After generation the application checks compliance. If needed it asks the configured rewriting AI for one corrective pass. If still noncompliant, draft generation fails safely and existing retry behavior applies. This may consume an additional AI request and does not guarantee exactly 90 posts out of every 100.
