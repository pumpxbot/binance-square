# V18 — APINEX / Custom AI diagnostics

- Preserves V17 settings-based API keys, Binance Square posting, images and automation.
- Custom OpenAI-compatible responses now validate `choices`, `message`, and `content` and support text-content arrays.
- Test AI now displays actionable locally generated RuntimeError messages instead of generic RuntimeError.
- Detects empty output and reasoning-only replies.
- Does not echo upstream error bodies or API keys into the dashboard.

## APINEX configuration
Rewrite provider: Custom
Base URL: https://api.apinex.bond/v1
Model: free/claude-sonnet-4.6
Save API key using Custom / APINEX API Key and click Save API Keys. Save settings, then Test writing AI.

No live APINEX request was made. A successful connection does not establish model identity or availability.
