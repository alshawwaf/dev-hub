# Put the hub sign-in in front of another app

This page shows how to let only people who are signed in to the hub open another app on the same server.

It suits apps that have no sign-in of their own. Nothing in the app changes: Traefik, which receives every visitor, asks the hub first. Traefik calls this "forward auth".

## What happens

1. At sign-in, the hub gives the browser a cookie for the whole domain, `.<DOMAIN>`. It lasts 8 hours and is renewed every hour while the hub is open.
2. Someone opens the protected app. Traefik asks the hub whether the visitor is signed in.
3. If yes, the hub answers 200 with the header `X-Forwarded-User: <email>`, and the app opens.
4. If not, the hub answers 302 and sends the visitor to its sign-in page. After the sign-in, the visitor returns to the address they asked for.

The hub only sends people back to `https` addresses on `<DOMAIN>`.

## What you need

- The hub on a server with Dokploy, with `DOMAIN` set, see [Run it on a lab host](deployment.md).
- The other app on a name under the same `<DOMAIN>`, with `https`.

This does not work with the local setup on `localhost`.

## Steps

1. Add these lines to the compose file of the other app. Replace `myapp` with its name and `8080` with its port.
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
2. Deploy the app again.
3. Open the app in a private browser window. You should see the hub's sign-in page, and the app after you sign in.

> [!NOTE]
> The backend tests cover the hub's answers. The labels themselves have no test. `dokploy-network`, `websecure` and `letsencrypt` are the names this example expects in your Dokploy. Do step 3 before you rely on it.

## Rules to keep it safe

- **Protect every route.** Attach the middleware to each router of the app. With a Cloudflare Tunnel, visitors may arrive on the `web` entry point. That router needs it too.
- **Close every other way in.** The app must be reachable only through Traefik. On an open port, anyone can write their own `X-Forwarded-User` header.
- **Host only apps you trust under `<DOMAIN>`.** Each of them receives the cookie. The cookie opens the protected apps and `/embed`, but the hub's own API does not accept it.
- **Programs cannot sign in.** Webhooks and API clients need their own router without the middleware.

## If it goes wrong

| You see | What to do |
|---|---|
| Traefik cannot reach the hub | The name `dev_hub_frontend` exists only when the hub's web page container is on `dokploy-network`. Check that the hub has its domain in Dokploy. |
| `Sign-in required. Set DOMAIN or HUB_URL to redirect to the login page.` | Both are empty in the hub. Set `DOMAIN` and deploy the hub again. |
| After the sign-in you land on the hub, not on the app | The app is not under `<DOMAIN>`. The hub does not send people there, and the app does not receive the cookie. |

<details>
<summary><b>Why the address goes through the web page container</b></summary>

The backend is not on the shared network. nginx in the web page container receives `/api/auth/forward` and passes it to the backend as `/auth/forward`.

</details>

[Back to the README](../README.md)
