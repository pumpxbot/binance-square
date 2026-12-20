# Opportunity Scanner for Binance Square

A focused workflow for crypto opportunities: scan the market, create a 1H chart with Entry/TP/Stop levels, review the post, and publish to Binance Square manually or automatically.

## Run locally
1. Install Python 3.11+ and Node.js 18+.
2. Copy `.env.example` to `.env`; set a dashboard password. Add a Writing AI key in **Simple settings** (Gemini with `gemini-3.5-flash-lite` by default) to generate original posts. Add a Binance Square OpenAPI key to publish.
3. Run `start_windows.bat` and open `http://127.0.0.1:5055`.
4. Open **Simple settings** to choose the writing AI provider, chart design (or Random), scan frequency, post sleep range, and whether to auto-publish. Settings save automatically; API keys are saved separately using their save buttons.
5. Press **Scan now** to prepare a post, or **Start scanner** to keep scanning automatically. Press **Stop scanner** whenever you want to stop the script.
6. With auto-publish OFF, review the chart and post, then publish manually from the dashboard. With it ON, Start scanner must be running.

AI writing is required to prepare opportunity drafts; AI scoring is not used. Use **Custom** for an HTTPS OpenAI-compatible Chat Completions provider, and enter its base URL, model, and API key. Provider keys are stored separately and never returned to the dashboard. The post sleep is randomly selected between the configured minimum and maximum after a successful post; after it ends, old opportunities and unpublished drafts are cleared while published history remains. Use **Install Square scripts** in settings before the first publish. Publishing requires the Binance Square OpenAPI key; an exchange trading key is not a substitute.

The dashboard has two isolated profiles, **Compte 1** and **Compte 2**. Each has its own settings, AI and Binance keys, scanner state, opportunities, drafts, publishing history, sleep timer, and 24-hour coin cooldown. Start or stop each profile independently; both can stay active on their own schedules. Existing settings and saved keys remain with Compte 1, while Compte 2 starts with defaults and no saved keys. The official Square scripts are shared because they contain no account credentials.

## Data and deployment
Settings and credentials are stored separately under `DATA_DIR`; SQLite data and generated charts are stored there too. Back up the entire data directory. On Railway, attach a persistent volume and set `DATA_DIR=/data` and `DASHBOARD_PASSWORD`.

The scanner uses public exchange market data. For each scan, AI selects one new opportunity using CoinGecko's 24-hour trending-search list (search interest, not a direct social-post or news-volume measurement); if none of the candidates are on that list, the AI chooses among them by setup quality. The same coin is not posted again within 24 hours of a confirmed post, even if its direction or quote pair changes. The dashboard shows only the latest three opportunities. The chart shows historical 1H candles; Entry, TP1–TP3 and Stop Loss are projections, not guaranteed fills or financial advice. Review posts before publishing.
