# V34 — Minimum score inclusive and authoritative

- Chart AI scoring now uses the configured `min_score` inclusively (`score >= min_score`).
- The AI's separate `decision: SKIP` field no longer vetoes an otherwise qualifying score. The displayed decision is derived from the numeric score.
- Existing chart-image requirements, verified/unverified preference, sequential draft generation, publish confirmation and Smart Sleep are unchanged.
- Previously scored events are not reprocessed automatically; test with a newly ingested chart after deployment.
