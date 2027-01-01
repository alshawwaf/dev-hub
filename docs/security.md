# Security

This page says what the hub protects, how it does so, and what it leaves open.

## Who can do what

| Who | Can |
|---|---|
| Anyone who reaches the hub | Read the list of apps at `/api/apps/` and the API reference at `/api/docs` |
| A signed-in user | Use the desktop, read the status cards, create `read` and `write` keys |
| An administrator | Change the catalog and the default layout, control apps through Dokploy, read the activity log |

> [!WARNING]
> The list of apps is public, although the desktop asks for a sign-in. It contains names, descriptions, addresses and Dokploy service numbers. It never contains an embed address, only whether there is one. Do not write secrets into a description or a normal address.

## Sign-in

- Passwords are stored as bcrypt hashes. There is no default password.
- A sign-in to the hub lasts 7 days. The cookie for other apps lasts 8 hours, and is sent only over `https`. Scripts in a page cannot read it.
- The two are not interchangeable: the hub's API refuses the cookie, and protected apps refuse the hub's token.
- A user marked inactive in the database cannot sign in, and their keys and sessions stop working.
- After a sign-in, the hub sends people only to `https` addresses on its own domain.

More in [Put the hub sign-in in front of another app](single-sign-in.md).

## Stored secrets

| What | How it is stored |
|---|---|
| API keys | SHA-256 hash only. The key is shown once. |
| Embed addresses, Dokploy address and token | Encrypted with AES-256-GCM. The key comes from `DEV_HUB_SECRET_KEY`. |
| The three required secrets | In `.env` or in Dokploy, never in this repository. `.env` is ignored by git. |

The Dokploy token is never sent to the browser. Embed addresses are sent only to signed-in users.

## Connections to other apps

- The address check and the `/embed` proxy call only addresses that an administrator entered.
- Both always check the certificate of the app, and do not follow a redirect to another host.
- The `/embed` proxy serves only signed-in, active users. It does not pass the hub's cookie or token on to the app.
- Other websites cannot show the hub's desktop inside their own page. nginx sends `X-Frame-Options` and `frame-ancestors` for that.

## Activity log

The hub records requests to its API: time, path, user, source address, result and duration. Values in the address whose name contains, for example, `password`, `token` or `secret` are replaced by `***`. Request headers are not recorded, except the name of the browser.

Some frequent requests are left out: `/embed`, the notices, the health check, the log itself, the sign-in check for other apps and the renewal of the session. The log keeps about 5000 entries and drops the oldest. Under heavy load, entries can be lost.

Administrators read the log in the **Activity** app. The Recent activity card shows the newest paths to every signed-in user.

[Back to the README](../README.md)
