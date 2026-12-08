V38: Conservative TradingView play-overlay cleanup.
- Requires a saturated blue triangular play icon surrounded by a light circular button in the right-hand preview region.
- Rejects ambiguous candidates; never removes chart drawings based solely on shape or location.
- Limits pixel reconstruction to the detected circular play button and its immediate shadow; no other workflow, settings, or data changes.
- Tested on the supplied dark TradingView BTC preview; detection succeeded. Some shadow/background blending may remain because original chart pixels underneath the overlay are unavailable.
