# V22 — Railway 24/7 deployment

1. Create a **private** GitHub repository and upload the contents of `crypto_news_bot/` (not the ZIP and not any `.env`/`data/` files). The `Dockerfile` must be at the repository root.
2. In Railway, choose **New Project → Deploy from GitHub Repo** and select that repository. Railway builds the Dockerfile.
3. Add a Railway **Volume** mounted at exactly `/data` to the same service, BEFORE the first production deployment. SQLite database, settings, uploaded keys, images, and downloaded Binance Square scripts live there. Do not run more than one replica.
4. Under Railway Variables, set `DASHBOARD_USER=admin`, `DASHBOARD_PASSWORD=<a long unique password>`, `AUTO_START=false`, `DATA_DIR=/data`. Add any AI/Binance keys in Railway Variables (or later via the password-protected Settings). Never commit keys to GitHub.
5. Generate a public HTTPS domain in Railway Networking. Visit the URL; your browser prompts for username and password. Dashboard and API are protected with HTTP Basic authentication. Use HTTPS only.
6. In the Dashboard, verify Monitor Stopped; press Start manually to begin monitoring. Configure providers and keys. If using Binance Square publishing, press **Install Scripts** once; this downloads the official Binance Square scripts to persistent `/data/square-post`. Node.js is installed in the image. Test manually before enabling Auto-Publish.
7. Close your browser: monitoring remains running in Railway. Use Railway logs to diagnose errors.

## Important limits and safety
- `gunicorn` MUST run with exactly **one worker and one Railway replica**. Multiple workers would duplicate monitoring/publishing. Threads are enabled for HTTP requests.
- Railway must have enough resources and must not be sleeping/stopped. Pricing and availability depend on your Railway plan.
- SQLite on a single mounted Volume is suitable for this one-instance deployment; do not scale horizontally.
- The browser-based X integration requires Playwright Chromium, a login profile, and extra container setup. It is **not provisioned in this image**. Keep `x_browser_enabled=false`; RSS and Bluesky work without it.
- The first launch starts with the packaged default config. Existing local news, drafts, prompts and API keys are **not** automatically transferred from your Windows machine. To migrate, securely move your local `data/` and `config.json` into the Volume (config must be `/data/config.json`); never commit them.
- HTTP Basic authentication protects the dashboard, but does not provide per-user accounts, audit logs, rate limits or 2FA. Use a strong unique password and HTTPS.
- The bot's existing Binance publish behavior and rate-limit logic were retained, not verified against the live Binance API. Start with Auto-Publish OFF and test carefully.
- Manual start: after every deploy/restart the monitor remains stopped until you press Start. Once started, it continues while the dashboard/browser is closed, as long as the Railway service stays online. Set Railway variable `AUTO_START=false` explicitly to override any previous value.
