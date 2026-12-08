# V63 — Opportunity-only fresh scan publishing

- Opportunity-only mode is shown prominently in Overview with scan progress, selected signal, draft/publish/sleep status.
- Every automatic completed scan selects at most one newly discovered opportunity (highest risk/reward from that scan), not the oldest existing WATCH alert.
- The selected signal is rendered as a real-chart image and saved as a draft even if Auto Publish is OFF.
- If Auto Publish is ON and Square publishing is ready, publish that draft with image using the existing shared Smart Sleep lock and pacing.
- After a successful publish, wait for Smart Sleep to finish, then run a fresh scan. Never publish older WATCH alerts from previous scans.
- Quick Auto Publish toggle is in Publishing & Smart Sleep settings.
- News and Chart modes are preserved; they can be disabled in Scanner Control Center.

Note: a successful publish requires a configured Square key, Node, installed official Square scripts, and a reachable Square service. Test with Auto Publish OFF first. Opportunity signals are rules-based and unverified; targets are risk-distance projections.
