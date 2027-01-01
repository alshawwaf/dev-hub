# Run it on a lab host

This page explains how the hub runs on a server with Dokploy.

Dokploy is a program that installs and updates apps on a server. It uses Traefik, which receives the visitors and sends each one to the right app.

## The usual way: the installer

[ubuntu-dokploy-ai](https://github.com/alshawwaf/ubuntu-dokploy-ai) installs Docker, Dokploy and the whole suite on an Ubuntu server. The hub is one of its apps, at `https://hub.<DOMAIN>`. Follow the README of that repository. It fills in the variables below for you.

## By hand, in an existing Dokploy

1. Create a Compose service in Dokploy from `https://github.com/alshawwaf/dev-hub.git`.
2. Set the compose path to `./docker-compose.dokploy.yml`.
3. Enter the variables from the table below in the environment of the service.
4. Add the domain `hub.<DOMAIN>` to the service `dev_hub_frontend`, port `80`.
5. Deploy, then open `https://hub.<DOMAIN>` and sign in.

| Variable | Needed | Value |
|---|---|---|
| `DOMAIN` | yes | The domain of your apps, for example `example.com` |
| `DEV_HUB_DB_PASSWORD` | yes | See [Generate the secrets](../README.md#set-it-up) |
| `DEV_HUB_SECRET_KEY` | yes | The same |
| `DEV_HUB_SUPERADMIN_PASSWORD` | yes | The same |
| `SUPERADMIN_EMAIL` | no | `admin@<DOMAIN>` when empty |
| `HUB_URL` | no | `https://hub.<DOMAIN>` when empty |
| `DEVHUB_MCP_TOKEN` | no | See [the key from the environment](mcp-and-api-keys.md#a-key-from-the-environment) |

> [!WARNING]
> The server compose file does not stop when `DOMAIN` is empty. The hub then starts with broken app addresses, such as `https://guardrails.`, and keeps them.

## How the two compose files differ

| | `docker-compose.yml` | `docker-compose.dokploy.yml` |
|---|---|---|
| For | Your own computer | A server with Dokploy |
| Images | Built from this folder | Ready-made, from `ghcr.io/alshawwaf/dev-hub-backend` and `dev-hub-frontend` |
| Container names | Fixed: `dev_hub_db`, `dev_hub_backend`, `dev_hub_frontend` | Not fixed: look them up with `docker ps` |
| Empty `DOMAIN` | Uses `ai.alshawwaf.ca` | Gives broken addresses |
| Empty `SUPERADMIN_EMAIL` | Uses `admin@ai.alshawwaf.ca` | Uses `admin@<DOMAIN>` |

Neither file opens a port to the outside. On a server, Traefik reaches port 80 of the web page container.

## Updates

A GitHub workflow builds both images after every push to the `main` branch. The server file always asks for the newest image (`pull_policy: always`), so a new deploy brings the update. A change on another branch does not reach a server before it is merged, unless you build the images yourself.

Your data stays in the Docker volume `dev_hub_db_data`. At the start the backend adds missing database columns and app tiles.

> [!IMPORTANT]
> Before you update an older install, set the three `DEV_HUB_*` variables and make a backup of the database. Afterwards, look for `ERROR: migration failed` in the backend log. Keep the current database password, or [change it in the right order](configuration.md#database-password).

[Back to the README](../README.md)
