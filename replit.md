# Running the avatar service on Replit

This repository contains a native SwiftUI iPhone app and a separate Python avatar
service. Only the avatar service is configured to run here. Building the iPhone
app still requires macOS/Xcode or the existing GitHub Actions build.

## Run

Use the **Avatar service** workflow, which runs:

```sh
BLOX_HOST=0.0.0.0 PORT=8000 python server/avatar_api.py
```

Python dependencies are recorded in `pyproject.toml` and `uv.lock`.
Restore them with `uv sync`. No frontend or database is required.

Required Replit Secrets:

- `ROBLOX_COOKIE`: the raw `.ROBLOSECURITY` cookie from a dedicated Roblox account.
  This grants account access. Never paste it in chat, commit it, or log it.
- `BLOX_API_KEY`: a long random private access key. Use a URL-safe value if
  configuring the iPhone app's base URL.

`BLOX_PUBLIC` may be set to the externally reachable base URL, including the
access-key path. In the development workspace it defaults to the runtime's
HTTPS development domain followed by the URL-encoded access key. For a published
service, explicitly set it to that service's actual public base URL.
Do not use the workspace domain as a production URL.

## Endpoints and access

- `GET /health`: public process health, no Roblox requests.
- `/ci-key`: requires a valid GitHub OIDC token from the trusted repository's
  main-branch build workflow.
- All remaining routes require `Authorization: Bearer <BLOX_API_KEY>` or an
  `/<BLOX_API_KEY>/` URL prefix, including cached model/texture downloads.
- `GET /budget`: render budget.
- `POST /look` with JSON `{"user":"builderman"}`: fetch an avatar.
- `GET /game/<universeId>` and `/badges/<userId>`: Roblox metadata.
- `GET /file/<modelKey>/<filename>`: cached model or texture.

The iPhone app build uses the published service domain `https://roblox-larp.replit.app`.
The repository's
macOS workflow requests the service key through `/ci-key` using GitHub's signed
OIDC identity; that endpoint is limited to `UnLaugh/roblox-larp`'s trusted
`main`-branch build workflow. The build masks the key in logs and embeds it in
the unsigned IPA, where it can be extracted; the Roblox cookie remains
server-side. A published VM deployment keeps the avatar cache and rate-limit
state available for the installed app. For development, the Avatar service
workflow must remain running.

The original loopback/reverse-proxy configuration and cookie/key file fallbacks
remain supported. Direct external binding requires `BLOX_API_KEY`.

The optional Node/Chrome renderer under `server/render/` is not enabled.
Without it, the service uses Roblox's renderer and its hourly limits.
The cache defaults to the ignored `cache/` directory; this is disposable data,
not durable storage.

## Verify

```sh
python -m unittest discover -s server -p 'test_*.py' -v
```

The imported `python server/avatar_api.py demo` additionally makes real Roblox
requests, needs working credentials, and can consume render quota.
