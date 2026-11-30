---
name: GitHub connector readiness
description: What to check when this Repl's GitHub connector appears attached but cannot be used.
---

The GitHub connector returned `attached: true` from `addIntegration`, but continued to report `status: connect`, and `listConnections("github-source-control")` returned no connections. Repeating the status search did not make it ready. The integration proposal also failed validation for this connector.

**Why:** An attachment acknowledgement was not evidence that repository API access was available, so attempting GitHub operations would be unsafe and futile.

**How to apply:** Before triggering workflows or changing branches, confirm `searchIntegrations` reports `ready` and that a connection is available. If it remains `connect`, ask the user to finish connecting GitHub in the Replit Integrations UI.
