# V23 — Manual start and resolved AI errors

- Default `AUTO_START=false` in Dockerfile and Gunicorn entry point. Railway Variables override Docker defaults: **set `AUTO_START=false` in Railway**, especially if it was previously true.
- AI scoring warning clears on the next successful scoring call or successful scoring API test; new failures still show.
- AI rewrite warning clears on successful rewrite API test; existing successful rewrite flow already clears it.
- Other error categories are not hidden by unrelated successful requests.
- After Railway redeploy, press Start once. Closing the browser does not stop the bot.
