# V53 — Tiny Play Button Fix (tested)

- Adds `remove_tiny_play_on_light_chart()` ahead of the existing V52 detectors.
- Detects the small blue right-facing play glyph even when the chart background outside the white badge is white.
- Validates glyph size, right-facing shape, position, and white ring before changing pixels.
- Only patches a small circular region; keeps previous detectors as fallback.
- Tested locally on the BTC chart cropped from the supplied Draft Studio screenshot: detected and removed; negative chart without a play button remained byte-identical in pixels.
- Existing drafts already saved with the old screenshot are not retroactively modified; new captures use the fix.
- No intentional changes to trading logic, scoring, rewriting, publishing, sleep, or draft IDs.
