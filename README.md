<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/banner-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="docs/readme/banner-light.svg">
  <img src="docs/readme/banner-light.svg" width="100%" alt="Dev Hub at a glance: every app of a demo lab on one desktop in your browser. You bring Docker, three secrets in a settings file and your domain. One command, docker compose up, starts it. You get a desktop with 20 app tiles, the API pages and a door for AI agents. In numbers: 20 app tiles, 14 own icons, 8 tools for agents, 3 secrets with no default, 3 containers and 58 backend tests.">
</picture>
</p>

**Dev Hub puts every app of a demo lab on one desktop in your browser.** You sign in, see an icon for each app, and open it in a window you can move and resize. Administrators decide which apps are in the catalog. It is the start page of the Check Point demo, training and AI apps that [ubuntu-dokploy-ai](https://github.com/alshawwaf/ubuntu-dokploy-ai) installs on a server.

<p align="center">
<a href="#set-it-up"><b>Set it up</b></a> &nbsp;·&nbsp;
<a href="#what-do-you-want-to-do">Tasks</a> &nbsp;·&nbsp;
<a href="#the-suite">The suite</a> &nbsp;·&nbsp;
<a href="#at-a-glance">At a glance</a> &nbsp;·&nbsp;
<a href="#how-it-works">How it works</a> &nbsp;·&nbsp;
<a href="#tests">Tests</a> &nbsp;·&nbsp;
<a href="#documentation">Documentation</a>
</p>

![The Dev Hub desktop: app icons on the left, the AI Guardrails Playground open in a window, live status cards on the right and the dock at the bottom](docs/screenshots/desktop.png)

<p align="center"><sub>The desktop with one app open. The picture was taken before the newest tiles and icons were added.</sub></p>

## Set it up

This runs the hub on your own computer. It starts the hub only, not the apps behind the icons. For a server with all the apps, see [Run it on a lab host](docs/deployment.md).

#### What you need

| Need | Why |
|---|---|
| **Docker** with Docker Compose | Runs the three parts of the hub: web page, backend and database. |
| **Git** | Downloads this repository. |
| A terminal with **openssl** | Makes the passwords. On Windows, use Git Bash: it includes openssl. |

#### Steps

1. Download the repository and go into its folder.
   ```bash
   git clone https://github.com/alshawwaf/dev-hub.git
   cd dev-hub
   ```
2. Make your own settings file, `.env`.
   ```bash
   cp .env.example .env
   ```
3. **Generate the secrets.** Run this command three times and paste each result into `.env`, after `DEV_HUB_DB_PASSWORD=`, `DEV_HUB_SECRET_KEY=` and `DEV_HUB_SUPERADMIN_PASSWORD=`. In the same file, write your email address after `SUPERADMIN_EMAIL=` and the domain of your apps after `DOMAIN=`.
   ```bash
   openssl rand -hex 32
   ```
4. Create a file named `docker-compose.override.yml` with this content. Without it the hub runs, but your browser cannot reach it.
   ```yaml
   services:
     dev-hub-frontend:
       ports:
         - "127.0.0.1:3001:80"
   ```
5. Build and start the hub.
   ```bash
   docker compose up -d --build
   ```
6. Open <http://localhost:3001> and sign in with your `SUPERADMIN_EMAIL` and `DEV_HUB_SUPERADMIN_PASSWORD`.

> [!IMPORTANT]
> Set `DOMAIN` before the first start. The app addresses are written into the database once, and a later change of `DOMAIN` does not update them. If you leave it empty here, the icons point to a default domain that is not yours.

#### What you should see

A sign-in page, then a desktop with 20 app icons and a dock. An icon opens its app only if that app runs at its address. If it does not, the window shows an error or a short note.

#### If it goes wrong

| You see | What to do |
|---|---|
| `set DEV_HUB_DB_PASSWORD in .env (see .env.example)`, or the same for another name | That value is empty in `.env`. Fill it in (step 3) and repeat step 5. |
| The browser cannot open `localhost:3001` | Check the file from step 4: its name, and the spaces at the start of each line. Repeat step 5. |
| `Incorrect email or password` | Use the email and password that were in `.env` at the first start. Changing the password there later [has no effect](docs/configuration.md#change-a-secret-on-a-running-install). |
| `Invalid email or password` right after the first start | The backend may have started before the database was ready. Run `docker compose restart dev-hub-backend`. |
| The icons lead to the wrong domain | `DOMAIN` was empty or different at the first start. [Correct the addresses](docs/app-tiles.md#change-an-app). |

## What do you want to do?

<table>
<tr>
<td width="33%" valign="top"><a href="docs/deployment.md"><img src="docs/readme/task-deploy.svg" width="48" height="48" alt="Icon: a server"></a><br>
<b><a href="docs/deployment.md">Run it on a lab host</a></b><br>Put the hub on a server with Dokploy.</td>
<td width="33%" valign="top"><a href="docs/app-tiles.md"><img src="docs/readme/task-tile.svg" width="48" height="48" alt="Icon: app tiles with a plus sign"></a><br>
<b><a href="docs/app-tiles.md">Add or change an app tile</a></b><br>Name, icon, address, and start or stop.</td>
<td width="33%" valign="top"><a href="docs/single-sign-in.md"><img src="docs/readme/task-signin.svg" width="48" height="48" alt="Icon: a shield with a check mark"></a><br>
<b><a href="docs/single-sign-in.md">Protect another app</a></b><br>Ask for the hub sign-in before the app opens.</td>
</tr>
<tr>
<td width="33%" valign="top"><a href="docs/mcp-and-api-keys.md"><img src="docs/readme/task-agent.svg" width="48" height="48" alt="Icon: a robot head"></a><br>
<b><a href="docs/mcp-and-api-keys.md">Let an AI agent use the hub</a></b><br>Create an API key and connect the agent.</td>
<td width="33%" valign="top"><a href="docs/configuration.md#change-a-secret-on-a-running-install"><img src="docs/readme/task-secret.svg" width="48" height="48" alt="Icon: a key"></a><br>
<b><a href="docs/configuration.md#change-a-secret-on-a-running-install">Change a secret</a></b><br>What each change does when there is data.</td>
<td width="33%" valign="top"><a href="docs/development.md"><img src="docs/readme/task-code.svg" width="48" height="48" alt="Icon: code brackets"></a><br>
<b><a href="docs/development.md">Work on the code</a></b><br>Run the backend and the page without Docker.</td>
</tr>
</table>

## The suite

These 20 tiles are added at the first start. Each address is a name under your domain: `guardrails` means `https://guardrails.<DOMAIN>`.

| App | What it does | Address |
|---|---|---|
| [AI Guardrails Playground](https://github.com/alshawwaf/ai-guardrails-demo) | Tests AI security guardrails | `guardrails` |
| [Training Portal](https://github.com/alshawwaf/training-portal) | AI development training platform | `training` |
| [AI Basic Training](https://github.com/alshawwaf/ai-basic-training) | Lessons on machine learning, neural networks and generative AI | `learn` |
| [Docs to Swagger](https://github.com/alshawwaf/cp-docs-to-swagger) | Converts API documentation to OpenAPI | `swagger` |
| [Drawbridge](https://github.com/alshawwaf/Drawbridge) | Connectors and simulators for lab integrations | `dcsim` |
| [PolicyPilot](https://github.com/alshawwaf/PolicyPilot) | Turns a ticket into a Check Point policy change | `policypilot` |
| [Identity Provider (IdP)](https://github.com/alshawwaf/SAML_IDP_Simulator) | Simulates SAML sign-in and SCIM user provisioning | `idp` |
| [Threat Prevention Server](https://github.com/alshawwaf/cp_demo_server) | Tests IPS, malware emulation and network controls | `threat` |
| [Script Builder](https://github.com/alshawwaf/cp-script-builder) | Generates firewall deployment scripts | `scriptbuilder` |
| n8n Workflow ¹ | Automates work with AI workflows | `n8n` |
| Open WebUI ¹ | Chat page for AI models | `chat` |
| Flowise ¹ | Visual builder for AI flows | `flowise` |
| Langflow ¹ | Visual designer for AI pipelines | `langflow` |
| Langfuse ¹ ² | Shows traces, delay and cost of AI model calls | `trace` |
| AI-Infra-Guard ¹ ² | Scans models, agents and MCP servers for weaknesses | `aig` |
| [OpenClaw](https://github.com/openclaw) | Personal AI assistant gateway | `claw` |
| [Dokploy](https://github.com/alshawwaf/ubuntu-dokploy-ai) ² | Deploys, updates and routes every app on the host | `dokploy` |
| Narrated Video Builder | Turns slides and a script into a narrated video | `pages`, `/narrated-video-builder/` |
| Claude Code Agent | Claude Code rebuilt as n8n, Flowise and Langflow agents | `pages`, `/claude-code-agent/` |
| Gaia OS in SmartConsole | Configures Gaia OS on many gateways through Ansible | `pages`, `/gaia-os-in-smartconsole/` |

<sub>¹ Comes from the CP Agentic MCP Playground repository. ² Shows an Open app button that leads to a new browser tab. The others open inside the window, if the app allows it.</sub>

## At a glance

| Fact | Value |
|---|---|
| Address | `https://hub.<DOMAIN>` on a server, `http://localhost:3001` with the steps above |
| API reference | `/api/docs` at the same address |
| Ports inside Docker | Web page 80, backend 8000, database 5432. The compose files open none of them to the outside. |
| Required variables | `DEV_HUB_DB_PASSWORD`, `DEV_HUB_SECRET_KEY`, `DEV_HUB_SUPERADMIN_PASSWORD`. None has a default. |
| Where data lives | PostgreSQL 15, in the Docker volume `dev_hub_db_data` |
| Sign-in lasts | 7 days in the hub, 8 hours for the apps behind it (renewed every hour while the hub is open) |

## How it works

The web page is a React app, served by the web server nginx. nginx passes `/api` and `/embed` to the backend, so the browser only talks to one address. The backend is written in Python with FastAPI and keeps its data in PostgreSQL.

At every start the backend adds missing database columns, creates the first administrator if that user does not exist, and runs the **seed**: the step that fills the app catalog. The seed renames old tile names first, then adds the tiles that are missing.

## Repository map

```text
dev-hub
├── backend/                     the API (FastAPI)
│   ├── main.py                  entry point
│   ├── seed.py                  the app catalog and the first administrator
│   ├── sso.py                   the shared sign-in
│   ├── routers/                 one file per part of the API
│   └── tests/                   the backend tests
├── frontend/                    the web page (React)
│   ├── src/os/                  desktop, windows, dock, search, settings
│   ├── public/logos/            app icons
│   └── nginx.conf               web server settings
├── docs/                        the pages listed below
├── docker-compose.yml           local setup, built from this folder
└── docker-compose.dokploy.yml   server setup, with ready-made images
```

## Tests

There are 66 backend tests. They cover the required settings, the shared sign-in, the sign-in on `/embed`, the seed, the upgrade of an older database and the lock files of the packages. They use a temporary SQLite database, so they do not cover Docker, nginx, Traefik or PostgreSQL.

```bash
cd backend
pip install -r requirements-dev.txt
python -m pytest -q tests
```

The web page has no tests of its own. Its type check is in [Work on the code](docs/development.md#check-your-change).

## Documentation

| You want to | Read |
|---|---|
| Find your way around the desktop | [docs/desktop.md](docs/desktop.md) |
| Run the hub on a server | [docs/deployment.md](docs/deployment.md) |
| Look up a setting or change a secret (configuration) | [docs/configuration.md](docs/configuration.md) |
| Add, change, hide or restart an app | [docs/app-tiles.md](docs/app-tiles.md) |
| Put the hub sign-in in front of another app | [docs/single-sign-in.md](docs/single-sign-in.md) |
| Connect a script or an AI agent | [docs/mcp-and-api-keys.md](docs/mcp-and-api-keys.md) |
| Know what is protected, and what is not | [docs/security.md](docs/security.md) |
| Change the code | [docs/development.md](docs/development.md) |

<p align="center"><sub>Dev Hub · the start page of the <a href="https://github.com/alshawwaf/ubuntu-dokploy-ai">ubuntu-dokploy-ai</a> suite</sub></p>
