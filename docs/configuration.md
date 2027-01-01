# Configuration

This page lists every setting of the hub, and explains how to change a secret when the hub already has data.

## The variables in `.env`

| Variable | Needed | What it does |
|---|---|---|
| `DEV_HUB_DB_PASSWORD` | yes | Password of the database |
| `DEV_HUB_SECRET_KEY` | yes | Signs the sign-ins, and encrypts the stored settings |
| `DEV_HUB_SUPERADMIN_PASSWORD` | yes | Password of the first administrator |
| `DOMAIN` | see below | Domain of the apps, and of the shared sign-in. The hub belongs at `hub.<DOMAIN>`. |
| `SUPERADMIN_EMAIL` | no | Email address of the first administrator |
| `HUB_URL` | no | Public address of the hub, when it is not `https://hub.<DOMAIN>` |
| `DEVHUB_MCP_TOKEN` | no | Creates an [API key at the start](mcp-and-api-keys.md#a-key-from-the-environment) |

The compose files stop with the name of the variable when one of the first three is empty. What happens with an empty `DOMAIN` or `SUPERADMIN_EMAIL` depends on the [compose file](deployment.md#how-the-two-compose-files-differ).

`DOMAIN` is used for the app addresses only when a tile is added. A later change does not update the tiles that exist. [Edit them](app-tiles.md#change-an-app) instead.

<details>
<summary><b>The names inside the backend container</b></summary>

The compose files pass three values on under another name. You need these names only when you run the backend without Docker.

| Name in the backend | Comes from | Without it |
|---|---|---|
| `SECRET_KEY` | `DEV_HUB_SECRET_KEY` | The backend does not start |
| `SUPERADMIN_PASSWORD` | `DEV_HUB_SUPERADMIN_PASSWORD` | The backend does not start |
| `DATABASE_URL` | Built with `DEV_HUB_DB_PASSWORD` | SQLite at `/app/data/dev_hub.db`. The folder must exist. |

`DOMAIN`, `HUB_URL`, `SUPERADMIN_EMAIL` and `DEVHUB_MCP_TOKEN` keep their names.

</details>

The address and token of Dokploy are not variables. An administrator enters them in the hub under Settings, Integrations. They are stored encrypted, and the hub never shows the token again.

## The first administrator

At every start the hub looks for a user with the address in `SUPERADMIN_EMAIL`. If there is none, it creates an administrator with that address and the password in `DEV_HUB_SUPERADMIN_PASSWORD`. An existing user is left alone.

So a new address in `SUPERADMIN_EMAIL` adds a second administrator. The first one keeps access.

Use a real-looking address such as `admin@example.com`. The hub checks the form of the address.

## Change a secret on a running install

Each of the three secrets behaves differently once the hub has data. The commands are for the local setup. On a server, set the value in Dokploy and deploy again.

### Administrator password

Change it in the hub: Settings, Account. The value in `.env` is used only to create the user, so a change there has no effect on an existing user.

### Secret key

1. Put a new value after `DEV_HUB_SECRET_KEY=` in `.env`. Make it with `openssl rand -hex 32`.
2. Restart with the new value:
   ```bash
   docker compose up -d
   ```
3. Sign in again. Everyone is signed out.
4. Enter the Dokploy address and token again, and the embed address of each app that has one. The old values can no longer be read.

API keys keep working, because they do not depend on this key.

### Database password

PostgreSQL reads the variable only when the data volume is first created. Change the password inside the database first:

1. Set the new password. The command asks for it twice.
   ```bash
   docker exec -it dev_hub_db psql -U admin -d dev_hub -c '\password admin'
   ```
2. Put the same value after `DEV_HUB_DB_PASSWORD=` in `.env`.
3. Restart with the new value:
   ```bash
   docker compose up -d
   ```

Use only letters and digits, as `openssl rand -hex 24` gives you. The password becomes part of a web-style address, where other characters can break it. On a server, find the name of the database container with `docker ps`.

### Agent token

A new `DEVHUB_MCP_TOKEN` adds a new key at the next start. The key made from the old value keeps working until you revoke it in the **API Keys** app.

## Run the start-up step by hand

The step that fills the catalog runs at every start. It can be repeated safely. To run it without a restart:

```bash
docker exec dev_hub_backend python seed.py
```

What it changes on existing tiles is described in [What a restart changes](app-tiles.md#what-a-restart-changes).

[Back to the README](../README.md)
