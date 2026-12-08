# Binance Square integration — V12

## 1. Requirements
- Python dependencies: `start_windows.bat`.
- Install Node.js 18 or newer from nodejs.org; restart CMD after installing.
- Obtain a **Binance Square OpenAPI key** from https://www.binance.com/square/creator-center/home. This is NOT a trading API key.
- Add `BINANCE_SQUARE_OPENAPI_KEY=...` to your local `.env` file. Never share it or upload `.env`.
- Open Settings and click **Install official Binance scripts**. This downloads Binance's `square-post` skill from the official `binance/binance-skills-hub` GitHub repository. Requires network access on your PC.

## 2. Test safely
- Leave **Enable REAL auto-publishing** OFF.
- Start monitoring and wait for a new real Draft.
- Review the content and copyright permissions. Click **Publish to Binance Square** on that draft. This creates a REAL PUBLIC post.
- Verify the result on your Binance Square account.
- Only then turn on auto-publishing in Settings and save.

## 3. Posting schedule
- Monitoring and draft generation continue independently.
- Each successful Square post starts a random cooldown between configured min and max minutes.
- After cooldown, the bot ONLY considers drafts created after the cooldown ended. No backlog from the sleep period is posted.
- Auto-publishing requires the monitoring Start button and stops initiating new publishes after Stop.
- Conservative safety cap: 100 successful posts in a rolling 24-hour period.
- Binance official limits: 100 posts/day, 400 media uploads/day. Binance may impose other restrictions.

## 4. Images
- Source images are attached only if you explicitly enable the image toggle AND have reuse rights. Otherwise posts are text-only.
- Original images may be absent, expired, or inaccessible.

## 5. Failures and duplicates
- Every attempt is stored in SQLite. Ambiguous failures are NOT retried automatically, to prevent duplicate public posts.
- Check your Square account before taking further action.
- The official scripts are downloaded from Binance; their version can change. A live successful test requires your key and network.
- Do not expose the Flask server to the internet; it has no authentication and publishing endpoints can publish publicly.

Official documentation: https://www.binance.com/en/skills/detail/binance/square-post
