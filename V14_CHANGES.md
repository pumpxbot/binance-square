# V14 Multi-AI Provider Support

Select separate providers/models for Rewrite and AI Scoring in Settings. Supported: Gemini (native), OpenAI, Anthropic Claude (native), DeepSeek, xAI Grok, OpenRouter, and Custom OpenAI-compatible API.

Set matching key in `.env` (see `.env.example`), restart, select provider/model in Settings, Save, and Test. Custom endpoint must be HTTPS and support POST /chat/completions. Never paste API keys in dashboard fields.

Existing V13 Gemini behavior remains the default; old config files need the six new settings fields to show provider selection after upgrade, so migrate existing `config.json` by adding `rewrite_provider`, `rewrite_model`, `rewrite_base_url`, `score_provider`, `score_model`, `score_base_url`, or start with bundled config and copy your old preferences.

Provider model IDs and API availability can change; set an exact model ID if the default is unavailable. Provider API calls may incur charges. AI scoring and writing still have the same editorial prompts; other publishing logic was not intentionally modified.
