# V24 Smart Sleep Mode

- After confirmed Binance Square publication (automatic or manual confirmation), archive the published text and source into `published_posts` before clearing the transient drafts, retry queue, and news events.
- During the configured cooldown, suspend ingestion, AI scoring, drafting, and source polling. The dashboard shows a Sleeping countdown.
- After cooldown expires, source baselines are reset and monitoring resumes with newly observed news. The published archive persists on the Railway `/data` volume.
- Railway restarts still require manual Start. A cooldown already recorded in the database remains effective after Start.
- Publishing failures or ambiguous attempts do not trigger cleanup.
- The app requires a single Gunicorn worker for the in-process monitoring threads.
