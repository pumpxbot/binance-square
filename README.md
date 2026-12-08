# Crypto News Radar — independent experimental bot

A **standalone** dashboard and free-source news monitor for drafting Binance Square posts. It does **not** publish to Binance Square. It is not an official X firehose. No source can guarantee instant or exhaustive X coverage for free.

## Windows / RDP
1. Install Python 3.11+; ensure `py` works in Command Prompt.
2. Extract ZIP, double-click `start_windows.bat`.
3. Open `http://127.0.0.1:5055` on the RDP browser.
4. Open Settings and choose coin symbols, sources, minimum score and optional X accounts.
5. Put your Gemini key in `.env` (not in the dashboard); restart the app.
6. Click **Start monitoring** if paused. **Test news** inserts a clearly marked sample.

## X monitoring without X developer API
The optional browser mode uses your own visible, logged-in X browser session and periodically checks the latest posts. It is **not WebSocket** and may stop working due to X layout/login/rate-limit changes. It may be subject to X terms; use only if permitted. Install browser binaries once: `.venv\Scripts\python -m playwright install chromium`. Run `login_x_windows.bat` and sign in manually. Then enable X browser in Settings. It runs a persistent Chromium profile in the RDP session. **Never provide passwords to this bot.**

`Accounts` watches configured X handles. `Global` checks X search results for configured coin keywords, which is best-effort and not complete coverage. `Both` combines them. X can demand sign-in or challenge and then return no results. No promise of sub-second monitoring.

## Other sources
- RSS is polled on a schedule, not streamed.
- Bluesky Jetstream is a public WebSocket stream, **not X**. Broad social posts are noisy, so only items mentioning a configured coin plus a news-related term enter the review queue. It may disconnect and reconnect.

## Editorial safeguards
The bot checks recency, source, keyword relevance, urgency, and corroboration, with conservative heuristics. Scores are not financial forecasts or proof that news is true. Posts are **drafts for review**. It preserves facts, dates, figures and tone, but generates original wording and does not simply swap synonyms. Gemini failures create a concise source-attributed fallback. Original graphics are generated locally; third-party images are not automatically copied. Source links are shown.

Daily draft cap stops draft generation only; monitoring and event collection continue. SQLite database and images are in `data/`. To back up, copy `data/` and `config.json`. Never share `.env` or `x_profile/`.

## API
- `GET /api/status`, `GET /api/events`, `GET /api/drafts`, `GET /api/settings`
- `POST /api/settings`, `POST /api/start`, `POST /api/stop`, `POST /api/test`, `POST /api/generate/<event_id>`

Local-only dashboard. Do not expose port 5055 to the public internet without authentication.

## V2 light dashboard
- White responsive dashboard with Overview, News feed, Draft studio and Settings.
- Automatically updates every 3 seconds while the tab is visible. No manual page refresh needed.
- Enable or disable X, RSS and Bluesky separately from Settings; click Save settings.
- Existing news and drafts database is preserved when updating the app files.
- X still uses browser polling (not guaranteed instant); Bluesky is a WebSocket stream when connected.
