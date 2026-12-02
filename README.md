# Zeus — Public Portal & Entry Hub

Authoritative public-facing portal and gateway into the ecosystem.

## Architecture & Runtime Conventions
- **Active Branch:** `testing-ground` (feature and integration work happens here before release tagging).
- **Process Supervision:** Designed for `tmux` and `runit` supervision on Linux/Termux environments.
- **Configuration:** Copy `config/.env.example` to `config/.env` and set environment-specific values before running.

## Repository Layout
- `src/` — Core application or module logic
- `config/` — Configuration templates (`.env.example`)
- `scripts/` — Startup, service, and maintenance scripts
- `docs/` — Architecture notes, usage examples, and deployment guides

## Customer Usage & Collaborating on Builds
- **Evaluation & Custom Deployments:** Modules can be adapted for standalone workflows or integrated into broader operational stacks.
- **External Builders & Contributors:** Open an issue or pull request on `testing-ground` with reproducible setup notes, or reach out regarding custom build support and architecture extensions.
