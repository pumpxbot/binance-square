# V48 — Draft ID collision fix

- Root cause: `drafts.id INTEGER PRIMARY KEY` reused IDs after cycle cleanup while `square_post_log` and `square_publish_attempt` retained historical IDs. A new draft could be falsely rejected as `Already published`.
- Reserve unique, monotonic draft IDs transactionally in `runtime_meta.next_draft_id`, checking historical post/attempt/archive IDs.
- At startup, repair existing draft ID collisions without deleting publishing history or touching Binance credentials.
- Keep existing publish safety: ambiguous attempts are not automatically retried, and cooldown starts only after confirmed success.
- All other V47 logic is unchanged.
