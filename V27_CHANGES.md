# V27 — Separate Chart Scoring and Local No-Password Testing

- Chart Analysis Only now uses `chart_scoring_prompt` exclusively, without news scoring instructions.
- New editable Chart Analysis Scoring Prompt in Settings > AI Prompts, with reset/save.
- Existing persisted configs gain the new default automatically via configured_prompt().
- Localhost requests (`127.0.0.1` / `::1`) do not require a dashboard password if `DASHBOARD_PASSWORD` is unset.
- Railway/public deployments still require `DASHBOARD_PASSWORD`; optional `ALLOW_PUBLIC_NO_AUTH=true` bypasses protection and is NOT recommended on a public domain (API keys, controls, publishing endpoints exposed).
- Existing news scoring and manual start remain unchanged.
