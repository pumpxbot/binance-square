# V19: Safe provider error details

Test AI now shows the provider HTTP status and sanitized JSON error message/code instead of only a generic 402 description. Known secrets, token-like strings, URLs and email addresses are redacted, and output is length-limited.

## APINEX
Provider: Custom; Base URL: https://api.apinex.bond/v1; Model: free/claude-sonnet-4.6. Save settings and keys, then click Test Writing AI.

Do not send API keys, .env or data/api_keys.json. Rotate any API key previously pasted into a chat.

This change is diagnostic only: it does not bypass billing restrictions or guarantee the advertised free model works.
