# V16: failed publish behavior and custom AI endpoint

## Publish pacing
- Only a confirmed successful Square post creates a cooldown.
- Failed/ambiguous publishing attempts do not trigger sleep.
- The automatic worker continues to the next eligible new draft (on its next polling cycle).
- A failed/ambiguous draft is NOT automatically retried: timeout/network errors may have published despite no confirmation, so check Square before manually resolving it.
- Image drafts never silently fall back to text-only when image attachment is enabled.

## APINEX example (third-party, not verified)
APINEX advertises an OpenAI-compatible endpoint. If you trust the provider, configure Settings -> Rewrite Provider -> Custom, Rewrite Base URL `https://api.apinex.bond/v1`, Rewrite Model `claude-sonnet-5.5`, and add `CUSTOM_AI_API_KEY=...` to your private `.env` file. Do not share the key. Provider identity, free trial terms, and whether the model is genuine are not verified by this project. The same Custom API key is used for both scoring and rewriting if both use Custom.

Never send Binance API keys to third-party AI providers. Keep Auto-Publish off during testing.
