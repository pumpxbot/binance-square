# V47 — TradingView Crypto Ideas source

- New Settings source selector: Crypto Ideas Only (default) or General RSS.
- Crypto mode uses the public TradingView Crypto Ideas webpage via Playwright, not an official RSS endpoint.
- Only chart idea links with machine-readable publication timestamps are processed; if none are available, a visible monitoring error is raised. No silent fallback to general RSS.
- Existing freshness, duplicate, token, AI, screenshot, publishing and sleep logic retained.
- General RSS mode retains existing URL field and processing.

**Limitations:** Live TradingView access was not available in the build environment; Crypto Ideas extraction requires a real Railway test. TradingView layout and access controls can change.
