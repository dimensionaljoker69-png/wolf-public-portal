# Dreams of Chaos — Animated Pics & Media Vault

Animated pictures live outside the Google Docs here (`apps/ebook/dreams-of-chaos/media/`) and are tracked in `docs/dreams-of-chaos/media_manifest.json` so your docs stop crashing while every animated pic stays accounted for.

## How to Bring Your Animated Pics Over Safely

1. Copy `.gif` / `.webp` / `.mp4` files from `~/storage/downloads` or your working folders into `~/git_prod/Zeus/apps/ebook/dreams-of-chaos/media/`.
2. Update the `"file"` field in `docs/dreams-of-chaos/media_manifest.json` (or `ANIMATED_PICS` in `apps/ebook/dreams-of-chaos/index.html`) for each chapter or section.
3. Keep heavy GIF loops out of the Google Docs themselves so mobile/desktop iframes load fast and never stall during edits.
