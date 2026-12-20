# Crypto News Radar V9 — Setup and operation

## Startup
1. Install Python 3.11+ and run `start_windows.bat`.
2. Copy `.env.example` to `.env`, fill `GEMINI_API_KEY` from Google AI Studio, and set `GEMINI_MODEL` to a model listed for your account. Never share `.env`.
3. Restart the app after changing `.env`. Visit http://127.0.0.1:5055.
4. Under Settings click **Check Gemini API**. This checks authenticated model availability and `generateContent` support, but not quotas or generation success.
5. Monitoring starts **Stopped**. Click **Start** to begin; click **Stop** to halt collection. Already-running requests can finish.

## Workflow
- Bluesky WebSocket, RSS polling, and optional X browser polling collect new posts.
- Age and relevance filters reject some stale/off-topic items. These are heuristics, not independent fact checking.
- Optional Gemini AI scoring assesses reader interest and rejects some low-quality items.
- Eligible events generate original English draft text automatically, with emojis if appropriate.
- Source images are reused when obtainable; otherwise posts are text-only, no generated graphics.
- Review facts and rights to source images before publishing. Copy drafts to Binance Square manually.

## Binance Square API
There is **no verified Binance Square publishing API integration** in this build. A Binance exchange/trading API key does **not** authorize posting to Square. Do not paste Binance trading keys or secrets into this bot. No automatic publishing or engagement-metrics retrieval is claimed.

## Settings
Edit sources, RSS feeds, followed X accounts, scoring threshold and auto-generate options in Settings. `config.json` stores settings; `data/news.db` stores events/drafts. Old `post_metrics` tables from previous versions may remain in an existing database but are unused.

Opportunity Scanner chart images use real 1H candles and clearly labeled Entry, TP1–TP3, and Stop Loss levels. In Settings, choose one of five chart designs or **Random** to select a design for each newly generated alert or TP/SL update image.

## Troubleshooting
- 404 model: check `.env` model and use **Check Gemini API**.
- 429: quota/rate limits; wait or use a model with available quota.
- Timeout: network or service delay; retry logic handles temporary errors.
- Start/Stop: use the dashboard buttons, not browser reload, to change monitor state.
- Never publish unverified security incidents or market claims without checking primary sources.


## V11 posting interval
See `SQUARE_API_STATUS.md`. Drafts are generated continuously; posting cooldown starts only when you manually publish a post and click **Mark posted manually**. Binance Square auto-posting is NOT connected.


## V12 Binance Square API
See `BINANCE_SQUARE_SETUP.md` for OpenAPI key, official script installation, public test post, auto-publish, sleep logic and safety notes.


## V13 — Human-style Gemini rewriting
- Drafts use a crypto-native, natural English creator voice, not a fixed press-release template.
- Long news is NOT automatically shortened. Relevant source details are retained; source body ingestion is capped at 3,000 characters upstream.
- Emojis and punctuation are contextual, optional and varied. No mandatory BREAKING opener or engagement question.
- Only genuinely relevant cashtags should appear. The old forced keyword-based cashtag suffix was removed.
- Gemini must not invent facts. AI output still requires review before public publishing.
- Gemini API model is read from `GEMINI_MODEL` in `.env`; restart after changes.
- Square API setup and posting controls remain as described in `BINANCE_SQUARE_SETUP.md`.
- Existing saved drafts are not rewritten automatically; only new drafts use this prompt.
