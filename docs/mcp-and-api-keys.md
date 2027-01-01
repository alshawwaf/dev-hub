# Let a script or an AI agent use the hub

This page explains how to create an API key and connect an AI agent to the hub.

An API key is a password for a program. MCP (Model Context Protocol) is a common way to give an AI agent tools it can call.

## Create a key

1. Open **API Keys** from the dock.
2. Enter a name, choose the scopes and, if you want, an expiry date.
3. Copy the key. The hub shows it once and stores only a fingerprint of it (SHA-256).

| Scope | What the key may do |
|---|---|
| `read` | Read only |
| `write` | Also send changes, but not the ones reserved for administrators |
| `admin` | Everything its owner may do as an administrator. Only an administrator can create one. |

No key can change a password. You can revoke a key at any time in the same app.

## Connect an agent

Open **MCP** from the dock. It shows the address, creates a key and gives you the finished settings for Claude Desktop, Cursor, VS Code and n8n.

The address is `https://hub.<DOMAIN>/api/mcp`. Each call carries the header `Authorization: Bearer <key>`.

| Tool | What it does | Needs |
|---|---|---|
| `list_apps` | Lists all apps | any valid key |
| `get_app` | Shows one app | any valid key |
| `probe_app` | Checks whether an app answers and can be shown in a window | any valid key |
| `app_status` | Shows the state of the app in Dokploy | any valid key |
| `create_app` | Adds a tile | `admin` |
| `update_app` | Changes a tile | `admin` |
| `delete_app` | Deletes a tile | `admin` |
| `power_action` | Starts, stops, restarts or redeploys the app in Dokploy | `admin` |

The last four tools follow the same rules as the hub itself, see [Add or change an app tile](app-tiles.md).

## A key from the environment

If you set `DEVHUB_MCP_TOKEN`, the hub turns that value into a key with the scopes `read` and `write` at the start. An agent can then connect without a key made by hand.

> [!IMPORTANT]
> The value must start with `devhub_`. The hub stores any other value too, but refuses it with 401 when it is used.

This key can use the four reading tools. It cannot add, change, delete or restart an app. For that, create a key with the `admin` scope.

One way to make a value:

```bash
echo "devhub_$(openssl rand -hex 32)"
```

## The ready-made n8n workflow

[`devhub-agent.json`](devhub-agent.json) is a chat agent for n8n that uses these tools. After the import:

1. In the node **DevHub MCP**, replace the address `https://hub.alshawwaf.ca/api/mcp` with your own.
2. In the same node, choose a Bearer credential that holds your key.
3. In the node **OpenAI Chat Model**, choose your own OpenAI credential.

Use a key with the `admin` scope if the agent should change or restart apps. The note inside the workflow names `read` and `write` only, which is not enough for that.

## For scripts

The full API reference is at `/api/docs`. Its **Authorize** button accepts a key. The page loads its viewer from `cdn.jsdelivr.net`, so the browser needs internet access.

<details>
<summary><b>Technical details of the MCP server</b></summary>

- Streamable HTTP with JSON-RPC 2.0, at `POST /api/mcp`. Each request holds one call.
- Answers come as `text/event-stream` if the client asks for it, otherwise as JSON.
- The server keeps no state between calls.
- A sign-in token of the hub (JWT) works in place of a key.

</details>

[Back to the README](../README.md)
