# V15 — Binance Square image publishing safety fix

- If Attach original news image is ON and a draft has an original image, posting uses the official post-image.mjs script.
- Before any publish attempt, verify the image path stays within data/, the file exists, is nonempty, is readable, and the image script is installed.
- On preflight failure, stop without publishing text and show a specific error. No attempt is recorded, so the issue can be fixed and the same draft retried.
- If the image publishing script fails or its result is ambiguous, mark the attempt needs_review. Check Binance Square before retrying to prevent duplicates.
- If no source image exists, text-only publishing is still allowed. If the image toggle is OFF, text-only publishing is still allowed.
- This change cannot guarantee Binance accepts or displays the uploaded image. Confirm with a real manual test before enabling auto-publish.
