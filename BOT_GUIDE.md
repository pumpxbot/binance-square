# Opportunity Scanner — Setup and use

## Workflow
1. Configure a Writing AI provider and API key in Simple settings so each opportunity gets an original post. AI scoring is not used.
2. Start the scanner or press **Scan now**.
3. Review the opportunity, generated post and real 1H chart.
4. Publish from the dashboard, or enable **Automatically publish** in Simple settings before starting the scanner.

Choose **Custom** for an HTTPS API that supports OpenAI Chat Completions, then enter its Base URL, model name and API key. The post sleep is randomly selected between the configured minimum and maximum after each successful post.

The chart selector has five designs and a Random option. Each chart labels the coin, timeframe, Entry, TP1–TP3 and Stop Loss. TP levels are projections, not confirmed price levels.

## Binance Square
- Enter a Binance Square OpenAPI key in Simple settings and install the official scripts once. This key is only needed for Binance publishing.
- Auto-publishing only runs while the scanner is started. Turn it off to prepare drafts for manual review and publishing.
- Existing manual or automatic post history remains in the database.

## Data and access
`DATA_DIR` contains settings, protected API-key storage, the SQLite database and generated charts. Set `DASHBOARD_PASSWORD` for public deployments and use a persistent volume on Railway. Never commit `.env` or API keys.
