# V26 Chart Analysis Only (beta)

Enable Chart Analysis Only and add selected X handles or Bluesky DIDs in Settings. X accounts must also be entered in existing X accounts field and X browser monitoring enabled. Bluesky Jetstream identifies authors by DID; use DID, not handle.

Pre-AI candidate gate: requires a selected author, an attached image URL, chart/technical analysis terminology, and a crypto-market signal. This is **text and metadata based**: the image pixels are not analyzed. False positives and false negatives are possible. True chart image classification requires a separate vision-capable model/API and cost.

Existing AI scoring and rewrite are reused; prompts are adapted for chart analysis. Source image is retained unchanged if download succeeds. Enable 'Attach original source images' for Square publishing; image publishing still depends on the existing Binance integration. Chart mode does not bypass provider or Binance limitations.

Inline cashtag normalization adds $TICKER beside tracked coin mentions. Emoji styles remain 40/30/20/10; when emojis are requested the AI may use 1–5. No new AI vision calls are made. Settings and API keys persist under DATA_DIR.
