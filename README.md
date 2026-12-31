# Dev Hub

A macOS-desktop-style portal that ties the Check Point demo, training and AI/security suite together — each app opens in a draggable, resizable window on a shared desktop.

Dev Hub is the front door to the ecosystem. Deploy the whole suite with a single command via [ubuntu-dokploy-ai](https://github.com/alshawwaf/ubuntu-dokploy-ai).

## Overview

Instead of a plain link list, Dev Hub presents the suite as a **desktop OS**: apps live as icons on the desktop and in the dock, and each one opens framed in-place in its own window. It's the "jump server" for the [ubuntu-dokploy-ai](https://github.com/alshawwaf/ubuntu-dokploy-ai) stack — a login-gated internal portal where the catalog, layout, and app lifecycle are all managed from one place.

The React SPA is served by nginx, which reverse-proxies `/api` and `/embed` to a FastAPI backend, so the whole thing runs same-origin behind one hostname (`hub.<domain>`).

## The suite

Every app is reachable at `<subdomain>.<domain>` behind the same Traefik + Cloudflare Tunnel / Let's Encrypt edge. Dev Hub embeds each one in a window.

| App | What it does | Subdomain | Repo |
| --- | --- | --- | --- |
| **Dev Hub** | macOS-style desktop portal / launcher for the whole suite (this repo) | `hub` | [dev-hub](https://github.com/alshawwaf/dev-hub) |
| **AI Guardrails Playground** | Test LLM prompt-injection / jailbreak guardrails across providers (Azure OpenAI, OpenAI, Anthropic, Gemini, Ollama) | `guardrails` | [ai-guardrails-demo](https://github.com/alshawwaf/ai-guardrails-demo) |
| **CP Agentic MCP Playground** | Build AI agents (n8n, Flowise, Langflow, Open WebUI) over Check Point MCP servers, with Langfuse tracing | `n8n` · `chat` · `flowise` · `langflow` · `trace` | [cp-agentic-mcp-playground](https://github.com/alshawwaf/cp-agentic-mcp-playground) |
| **PolicyPilot** | Turn plain-language / ticket requests into safe Check Point access-policy changes | `policypilot` | [PolicyPilot](https://github.com/alshawwaf/PolicyPilot) |
| **Drawbridge** | Datacenter Simulator serving Check Point / CloudGuard-format datacenter feeds for PoV demos | `dcsim` | [Drawbridge](https://github.com/alshawwaf/Drawbridge) |
| **Threat Prevention Server** | Check Point threat-prevention demo / data server | `threat` | [cp_demo_server](https://github.com/alshawwaf/cp_demo_server) |
| **Training Portal** | Hands-on lab portal (Apache Guacamole remote access) | `training` | [training-portal](https://github.com/alshawwaf/training-portal) |
| **AI Basic Training** | Introductory AI / security training portal | `learn` | [ai-basic-training](https://github.com/alshawwaf/ai-basic-training) |
| **Docs to Swagger** | Convert Check Point API documentation into browsable OpenAPI / Swagger | `swagger` | [cp-docs-to-swagger](https://github.com/alshawwaf/cp-docs-to-swagger) |
| **Identity Provider (IdP)** | SAML / SCIM Identity Provider simulator for SSO demos | `idp` | [SAML_IDP_Simulator](https://github.com/alshawwaf/SAML_IDP_Simulator) |
| **OpenClaw** | Agentic browser (third-party), embedded in the hub | `claw` | third-party |
| **Script Builder** | Check Point deployment-script builder | `scriptbuilder` | `cp-script-builder` (private) |
| **Narrated Video Builder** | Turns a slide deck and a script into a narrated video | `pages` (`/narrated-video-builder/`) | |
| **Claude Code Agent** | Claude Code rebuilt as n8n, Flowise and Langflow agents | `pages` (`/claude-code-agent/`) | |
| **Gaia OS in SmartConsole** | Configures Gaia OS on many gateways from SmartConsole through Ansible | `pages` (`/gaia-os-in-smartconsole/`) | |

> The CP Agentic MCP Playground surfaces as several windows on the board (n8n, Open WebUI, Flowise, Langflow, and the Langfuse trace UI), all from the one repo.

## Features

- **Desktop OS metaphor** — dock, desktop icons, and draggable/resizable app windows with real traffic-light controls. Windows remember their size, position, and maximized state per user.
- **Folders** — right-click → New Folder (inline-named, macOS-style), drag apps in, color them, and open a Launchpad-style folder view.
- **Spotlight (⌘K)** — a command palette to search and launch any app from the keyboard.
- **Widgets rail** — live cards for System (host uptime / load / memory / disk), App health, API activity (sparkline), Errors today, and Recent activity; toggle and arrange per user.
- **In-window app embedding** — apps render inside a window via iframe. A server-side reachability + framing **probe** shows a clean "offline / not deployed / can't be framed" launcher card instead of a raw cross-origin error. A same-origin `/embed` reverse proxy is available for apps that block framing but tolerate a path prefix (direct embed + an edge `frame-ancestors` allowance is the default path).
- **Per-user layout** — each signed-in user's icon positions, dock/desktop placement, folders, widgets, icon colors, and theme (dark / light / **auto**) follow them across devices; the admin sets the shared default.
- **Admin management** — add, edit, rename, delete, and place apps from an in-window Application Settings panel; snapshot the current layout as everyone's default.
- **App lifecycle** — map an app to its Dokploy service and start / stop / restart / redeploy it from the hub (the hub refuses to power itself off).
- **API keys** — mint scoped `devhub_…` bearer keys (read / write / admin) for scripts and agents; only a SHA-256 hash is stored and the raw key is shown once.
- **MCP endpoint** — an MCP server at `/api/mcp` lets an LLM agent drive the hub (see [MCP server & agents](#mcp-server--agents)).
- **Activity log & notifications** — every request is captured (with sensitive values redacted) and admin actions raise a notification in the menu-bar bell.
- **Themed API docs** — a branded Swagger UI at `/api/docs` with an Authorize button that accepts a JWT or a `devhub_` API key.

## Screenshots

![The Dev Hub desktop with the AI Guardrails Playground open in a window](docs/screenshots/desktop.png)

## Quick start

Prerequisites: Docker and Docker Compose.

```bash
git clone https://github.com/alshawwaf/dev-hub.git
cd dev-hub
cp .env.example .env      # then fill it in, see below
docker compose up -d --build
```

### Generate the secrets

The compose files have no default passwords or keys and stop with a message that names the missing variable. Generate one value per variable and put each in `.env`:

```bash
openssl rand -hex 32   # DEV_HUB_SECRET_KEY
openssl rand -hex 24   # DEV_HUB_DB_PASSWORD
openssl rand -hex 16   # DEV_HUB_SUPERADMIN_PASSWORD
```

Use hex (or other URL-safe characters) for the database password, because it becomes part of `DATABASE_URL`.

Changing the values on an install that already has data:

- **`DEV_HUB_DB_PASSWORD`**: Postgres reads it only when the data volume is first created. On an existing volume, set the new password in the database first, then redeploy with the same value: `docker exec -it dev_hub_db psql -U admin -d dev_hub -c '\password admin'`.
- **`DEV_HUB_SECRET_KEY`**: a new key signs everyone out, and the stored embed URLs and Dokploy settings can no longer be decrypted, so enter those again. API keys keep working.
- **`DEV_HUB_SUPERADMIN_PASSWORD`**: used only to create the first admin. Change an existing password in the hub under Settings.

### What starts

`docker compose up` builds Postgres, the FastAPI backend, and the nginx-served frontend. The backend auto-applies migrations and seeds the app catalog + superadmin on startup.

The frontend container listens on port 80 internally, but the compose file **publishes no host port by design** (in production Traefik routes to it). To browse it locally, publish a port on the `dev-hub-frontend` service:

```yaml
    ports:
      - "3001:80"
```

then re-run `docker compose up -d` and open:

- **App**: http://localhost:3001
- **API docs**: http://localhost:3001/api/docs

Sign in with `SUPERADMIN_EMAIL` and the `DEV_HUB_SUPERADMIN_PASSWORD` you set in `.env`.

### Re-seed the catalog

The backend seeds on startup and is idempotent, so a redeploy loses nothing (data also persists in the `dev_hub_db_data` volume). To re-run the seed by hand:

```bash
docker exec dev_hub_backend python seed.py
```

## Deployment

In production Dev Hub runs as `hub.<domain>` inside the [ubuntu-dokploy-ai](https://github.com/alshawwaf/ubuntu-dokploy-ai) stack (bare-metal Ubuntu + Docker + Dokploy + Traefik, with a Cloudflare Tunnel or Let's Encrypt).

Dokploy builds `./backend` and `./frontend` from source using `docker-compose.dokploy.yml` and injects a rendered `.env`. There is no bundled reverse proxy or host port publishing there — Dokploy wires Traefik to the frontend service, and the frontend's nginx (`frontend/nginx.conf`) reverse-proxies `/api` and `/embed` to the backend so the app is served same-origin. The installer-supplied `.env` keys are `DOMAIN`, `DEV_HUB_DB_PASSWORD`, `DEV_HUB_SECRET_KEY`, `DEV_HUB_SUPERADMIN_PASSWORD`, `DEVHUB_MCP_TOKEN` (and optional `SUPERADMIN_EMAIL`, `HUB_URL`).

The in-app **Guide** (top-bar menu → Guide) walks through the full deployment.

## Configuration

Environment variables read by the backend:

| Variable | Description |
| --- | --- |
| `DATABASE_URL` | SQLAlchemy connection string. Defaults to SQLite at `/app/data/dev_hub.db`; the compose files set Postgres. |
| `SECRET_KEY` | Required; the backend does not start without it. The compose files fill it from `DEV_HUB_SECRET_KEY`. JWT signing key **and** the source of the AES-256-GCM key (its SHA-256) used to encrypt embed URLs and hub settings at rest. Pin it so sessions and encrypted values survive redeploys. |
| `DOMAIN` | Base domain used to derive the default app URLs (`<subdomain>.<domain>`) when seeding, and the parent domain of the sign-in cookie. |
| `HUB_URL` | Optional. Public address of the hub, used to send visitors to its login page. Defaults to `https://hub.<DOMAIN>`. |
| `SUPERADMIN_EMAIL` | Email of the first admin, created on seed (defaults to `admin@<DOMAIN>`). |
| `SUPERADMIN_PASSWORD` | Required. Password for the seeded admin. The compose files fill it from `DEV_HUB_SUPERADMIN_PASSWORD`. |
| `DEVHUB_MCP_TOKEN` | Optional. When set, seed provisions an active read+write API key whose secret is this token, so `/api/mcp` accepts `Bearer <token>` on a fresh deploy without minting a key by hand. Empty = no-op. |

The Dokploy control-plane URL + API token are **not** environment variables — an admin sets them in-app (encrypted at rest as `HubSetting` rows), and the token is never returned by any endpoint.

## One sign-in for the apps behind the hub

Signing in to the hub also sets a session cookie for the parent domain (`.<DOMAIN>`; HttpOnly, Secure, SameSite=Lax, 8 hours, renewed while the hub is open). Traefik can check it before a request reaches another app: its `forwardAuth` middleware asks the hub, which answers

- **200** with `X-Forwarded-User: <email>` when the session is valid and the user is active, or
- **302** to the hub's login page, which returns the visitor to the address they asked for. Only `https` addresses on `<DOMAIN>` are accepted as a return address.

To protect a route, add these labels to the service in the other compose project (`myapp` and port `8080` are placeholders):

```yaml
services:
  myapp:
    networks:
      - dokploy-network
    labels:
      - "traefik.enable=true"
      - "traefik.docker.network=dokploy-network"
      - "traefik.http.routers.myapp.rule=Host(`myapp.${DOMAIN}`)"
      - "traefik.http.routers.myapp.entrypoints=websecure"
      - "traefik.http.routers.myapp.tls.certresolver=letsencrypt"
      - "traefik.http.routers.myapp.middlewares=myapp-hub-auth"
      - "traefik.http.services.myapp.loadbalancer.server.port=8080"
      - "traefik.http.middlewares.myapp-hub-auth.forwardauth.address=http://dev_hub_frontend/api/auth/forward"
      - "traefik.http.middlewares.myapp-hub-auth.forwardauth.authResponseHeaders=X-Forwarded-User"

networks:
  dokploy-network:
    external: true
```

- The address goes through the hub's frontend container, whose nginx passes `/api/auth/forward` to the backend as `/auth/forward`. The backend itself is not on the shared network. `dev_hub_frontend` resolves once the hub's frontend is on `dokploy-network`, which Dokploy arranges when the hub has a domain there.
- Attach the middleware to every router of the app. With a Cloudflare Tunnel the public traffic may arrive on the `web` entrypoint, so that router needs it too.
- The app must be on a subdomain of `<DOMAIN>`, and reachable only through Traefik: `X-Forwarded-User` means nothing on a port that bypasses it.
- Every app under `<DOMAIN>` receives the cookie, so host only apps you trust there. The hub's API does not accept it as a credential.
- Clients that cannot sign in through a browser (webhooks, API clients) need a separate router without the middleware.

## MCP server & agents

Dev Hub exposes an MCP server (Streamable HTTP, JSON-RPC 2.0) at `POST /api/mcp` so an LLM agent can drive the hub programmatically. Tools are thin wrappers over the same functions the REST endpoints use:

- **Read** (any valid credential): `list_apps`, `get_app`, `probe_app`, `app_status`.
- **Admin** (admin JWT session or admin-scoped key): `create_app`, `update_app`, `delete_app`, `power_action`.

Authenticate with `Authorization: Bearer <devhub_ API key>` (or a JWT). A ready-to-import n8n workflow ships at [`docs/devhub-agent.json`](docs/devhub-agent.json); it authenticates with the `DEVHUB_MCP_TOKEN` set in the deploy environment, so the agent works on a fresh deploy without a human minting a key first.

## Tech stack

- **Frontend**: React 19, Vite, TypeScript, `react-router-dom` 7, `lucide-react` icons, axios; a hand-rolled CSS design system (deep-space glassmorphism).
- **Backend**: FastAPI (Python 3.11), SQLAlchemy, Pydantic; `python-jose` (JWT), `passlib`/`bcrypt`, `httpx`, `websockets`, and `cryptography` (AES-256-GCM).
- **Database**: PostgreSQL in production (SQLite fallback for local/dev).
- **Serving**: nginx serves the SPA and reverse-proxies `/api` and `/embed` to the backend (uvicorn, single worker — the DB pool and sync threadpool are sized per process).
- **Packaging**: Docker + Docker Compose; deployed via Dokploy / Traefik.

## Development

- **Frontend**: `cd frontend && npm install && npm run dev` (Vite dev server). `npm run build` type-checks and builds; `npm run lint` runs ESLint.
- **Backend**: a standard FastAPI app under `backend/` — `pip install -r requirements.txt` then `uvicorn main:app --reload` (set `SECRET_KEY` and `SUPERADMIN_PASSWORD`; set `DATABASE_URL`, or let it fall back to SQLite). `init_db()` applies lightweight column migrations and `seed.py` seeds the catalog.
- **Backend tests**: `cd backend && pip install -r requirements-dev.txt && python -m pytest`. They use a temporary SQLite database and generated secrets.

## Security

- **Login-required** JWT authentication; the desktop is gated and admin actions are role-checked. `devhub_` API keys carry `read`/`write`/`admin` scopes enforced centrally (a read-only key can never mutate anything).
- App **embed URLs** (which can carry tokens) and hub **settings** (e.g. the Dokploy token) are stored **AES-256-GCM encrypted at rest** and only served from authenticated endpoints.
- The `/embed` proxy serves only signed-in, active users.
- The `/embed` proxy and the reachability probe **only ever hit admin-registered app URLs** (never user input), always verify upstream TLS, and never follow off-host redirects (no open-proxy / SSRF surface).
- nginx sets `frame-ancestors` / `X-Frame-Options` on the hub itself and never caches the SPA shell, so redeploys are picked up immediately.
- Request activity is logged with sensitive query values and headers redacted.
