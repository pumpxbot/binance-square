# V17 — API keys from Settings

Open Settings → Multi-AI Providers → API Keys. Enter your provider's key and click **Save API Keys**, then configure Provider, Model ID, and Custom Base URL above and click **Save settings**. Test the AI after saving both.

For APINEX use Provider **Custom**, Model **claude-sonnet-5.5**, Base URL **https://api.apinex.bond/v1**, and enter the APINEX key under **Custom / APINEX**. This service's authenticity and free-trial terms are not independently verified.

Keys are stored locally in `data/api_keys.json`, not `config.json`, and are not sent back to the dashboard. Do not share or back up this file publicly. Restrict access to the Windows account and protect the RDP machine. The optional `.env` remains supported for backwards compatibility and non-key settings; it is not required for AI and Binance API keys entered in Settings. Existing .env credentials still work unless a saved Settings key overrides them.

Only use this dashboard locally at 127.0.0.1; do not expose it to the internet. If you migrate to another computer, re-enter the keys or securely transfer the local secrets file.
