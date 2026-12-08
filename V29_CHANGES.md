# V29 — Sequential chart scoring and TradingView chart screenshots

- Chart Analysis Only queues candidate events and scores them **one by one** in one worker (rather than one AI thread per event).
- Stops scoring as soon as the first candidate meets the AI score threshold and returns DRAFT; drafts only that candidate when Auto Generate is enabled. Further incoming chart events are ignored until the successful post starts Smart Sleep (or until a manual Stop/Start).
- AI errors stop the serial worker instead of scoring every remaining item with a broken provider.
- For TradingView chart ideas without a usable RSS image, attempts a screenshot of the interactive chart widget from the public idea page with headless Chromium. Animated GIF images also use the screenshot path.
- Dockerfile installs Playwright Chromium dependencies for Railway. Build will take longer and use more storage.
- Screenshot can fail due to consent/login, anti-automation, lazy loading or TradingView UI changes. On failure the candidate is SKIPPED rather than publishing an empty/incorrect image. The source page remains subject to TradingView image reuse rules.
- News mode scoring remains unchanged. Smart Sleep, Published Posts, Clean Dashboard, manual Start and settings remain.

Important: Only use original charts with permission to republish. Test with Auto Publish OFF first.
