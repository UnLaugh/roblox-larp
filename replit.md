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
- All other routes require `Authorization: Bearer <BLOX_API_KEY>` or an
  `/<BLOX_API_KEY>/` URL prefix, including cached model/texture downloads.
- `GET /budget`: render budget.
- `POST /look` with JSON `{"user":"builderman"}`: fetch an avatar.
- `GET /game/<universeId>` and `/badges/<userId>`: Roblox metadata.
- `GET /file/<modelKey>/<filename>`: cached model or texture.

The iPhone app can use the access-key-prefixed service URL as its `BloxAPI`
base URL. Its existing configuration has not been changed. Treat that URL as
a credential; do not publish screenshots, logs, or links containing it.
The repository's macOS build workflow requests the key through `/ci-key` using
GitHub's signed OIDC identity. That endpoint is limited to the repository's
trusted `main`-branch build workflow. The build masks the key in logs and embeds
it in the IPA, where it can be extracted; the Roblox cookie remains server-side.
The build workflow uses this Repl's development domain, so the service workflow
must remain available for the installed app to reach it. This is not a published
production endpoint.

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
