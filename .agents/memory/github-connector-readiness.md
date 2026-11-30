---
name: GitHub connector readiness
description: What to check when this Repl's GitHub connector appears attached but cannot be used.
---

The GitHub connector returned `attached: true` from `addIntegration`, but continued to report `status: connect`, and `listConnections("github-source-control")` returned no connections. However, the repository's configured `origin` remote could still read `main` with `git ls-remote`.

**Why:** The connector API and the workspace's Git remote are separate access paths. A disconnected connector status does not mean the repository remote is unavailable.

**How to apply:** If GitHub API access is unavailable, test the configured remote with a read-only `git ls-remote` before concluding GitHub is disconnected. Do not push or trigger CI until the user authorizes the external repository change.
