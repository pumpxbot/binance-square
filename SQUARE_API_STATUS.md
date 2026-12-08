# Binance Square posting — integration status (V11)

No officially documented Binance Square create-post endpoint has been verified. Binance Spot/Trading API keys **cannot** be used to publish Square posts. The app never requests or stores Binance API credentials and does not post automatically.

## What works now
- AI monitoring, scoring and draft generation are unchanged and do not sleep.
- After publishing a draft yourself on Square, click **Mark posted manually** on that draft. This is a local acknowledgement only.
- This records the successful manual publication and starts a random cooldown between `square_sleep_min_minutes` and `square_sleep_max_minutes`.
- During cooldown, news collection and drafts continue; those older drafts are not eligible for the next publication.
- When cooldown expires, wait for a **newly created** draft; older drafts cannot be marked as the next post.
- This is an application workflow guard, not a platform publishing API. It does not verify that the user really posted.

## Future official integration
Only connect a documented Square publishing endpoint with verified permissions, content and image requirements, and explicit authorization. Do not use trading keys, scraped session cookies, or undocumented endpoints.
