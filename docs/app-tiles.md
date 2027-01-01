# Add or change an app tile

This page explains how an administrator adds, changes, hides and restarts the apps on the desktop.

## Add an app

1. Open the **DevHub** menu at the top left and choose **Add application**.
2. Fill in the name, category, description, live address and GitHub address. All five are required.
3. Choose an icon: an uploaded picture, a web address, a file in `/logos/`, an emoji, or one of the nine built-in symbols (see below).
4. Turn on **Open in a window** if the app may be shown inside another page.
5. Choose **Deploy to Hub**. This only adds the tile. It does not install the app.

The built-in symbols are written as `lucide:Name`, with one of these names: `Server`, `Terminal`, `KeyRound`, `GraduationCap`, `Sparkles`, `ShieldCheck`, `Clapperboard`, `Bot` or `SlidersHorizontal`. Any other name shows `Sparkles`.

## Change an app

Right-click the icon and choose **Edit app**. You can also open **Application Settings** from the dock, which lists all apps.

The form asks for a GitHub address. Three tiles of the catalog have none: Narrated Video Builder, Claude Code Agent and Gaia OS in SmartConsole. To save a change to one of them, fill in an address.

## Hide or delete an app

- **Hide** a tile of the built-in catalog: Settings, Apps & Layout, **Hidden**. This lasts.
- **Delete** a tile you added yourself: right-click it and choose **Delete app**.

> [!IMPORTANT]
> A tile of the [built-in catalog](../README.md#the-suite) that you delete comes back at the next start. If you rename one, the next start adds a second tile under the original name. The hub recognises its own tiles by name.

## What a restart changes

At every start the hub compares its tiles with the catalog in [`backend/seed.py`](../backend/seed.py), in this order:

1. It renames tiles that still have a former name, for example `Policy Pilot` to `PolicyPilot`.
2. It adds the tiles that are missing.
3. It sets the icon of 12 of its own apps, but only where the icon is empty or an earlier default. An icon you chose stays. The own icons are 14 SVG files in [`frontend/public/logos`](../frontend/public/logos).
4. It sets how apps open. **Open in a window** is turned on again for 14 tiles of the catalog, and **Same-origin proxy** is turned off for every app.

Names, descriptions and addresses that you changed stay as they are. There is one exception: the n8n tile moves from its former address `workflow.<DOMAIN>` to `n8n.<DOMAIN>`.

## How an app opens

| Setting | What happens |
|---|---|
| **Open in a window** on | The hub shows the app's own address inside the window. |
| **Open in a window** off | The window shows a card with an **Open app** button, which opens a browser tab. |
| **Embed URL** filled in | The window shows this address instead. It can contain a token, so it is stored encrypted and given only to signed-in users. |
| **Same-origin proxy** on | The hub fetches the app itself and passes it on under `/embed`. The next start turns this off again. |

Before it shows an app in a window, the hub checks the address. If the app is missing, reports an error or refuses to be shown inside another page, you see a card with the reason.

To let the hub show an app, the app must allow it. Its `Content-Security-Policy` header needs the hub's address under `frame-ancestors`, and it must not send an `X-Frame-Options` header that forbids it.

<details>
<summary><b>Why the proxy is switched off at the start</b></summary>

The proxy gives an app a longer address, `/embed/<number>/`. Many apps with their own sign-in, or with pages built in the browser, do not work under such an address. The proxy remains in the code and serves only signed-in users. It passes at most 8 MB in each direction for each request.

</details>

## Start, stop and restart an app

The hub can control apps that run in Dokploy.

1. In Settings, Integrations, enter the address and an API token of Dokploy. Choose **Save & Test**.
2. Edit the app and choose its service under **Deployment (Dokploy)**.
3. In **Application Settings**, use the power button of the app.

Dokploy has no restart for Compose services, so the hub offers **Redeploy** instead. The hub refuses these actions for its own address.

The calls were written for Dokploy v0.29.7.

[Back to the README](../README.md)
