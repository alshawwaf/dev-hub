# Work on the code

This page explains how to run the backend and the web page without Docker, and how to check a change.

## What it is made of

| Part | Built with |
|---|---|
| Web page | React 19, TypeScript, Vite, react-router-dom 7, axios, lucide-react icons, own CSS |
| Backend | Python, FastAPI, SQLAlchemy, Pydantic, python-jose, passlib with bcrypt, httpx, websockets, cryptography |
| Database | PostgreSQL 15. SQLite for the tests and for local work. |
| Web server | nginx, which serves the page and passes `/api` and `/embed` to the backend |

The Docker images use Python 3.11 and Node 20. The backend's packages need Python 3.11 or newer.

## Run the backend

The commands are for a bash terminal.

1. Install the packages.
   ```bash
   cd backend
   pip install -r requirements.txt
   ```
   `requirements.txt` is a lock file: it names one version and the checksums of every package, and pip installs exactly that.
2. Set the values for this terminal. The database becomes one file next to the repository folder.
   ```bash
   export SECRET_KEY=$(openssl rand -hex 32)
   export SUPERADMIN_PASSWORD=$(openssl rand -hex 16)
   export SUPERADMIN_EMAIL=admin@example.com
   export DOMAIN=example.com
   export DATABASE_URL="sqlite:///../../dev_hub.db"
   ```
3. Start it.
   ```bash
   uvicorn main:app --reload
   ```

The API reference is then at <http://localhost:8000/docs>. Show the password with `echo "$SUPERADMIN_PASSWORD"`. The hub uses it only when it creates the user, so keep it for the next time.

## Run the web page

In a second terminal:

```bash
cd frontend
npm ci
VITE_API_URL=http://localhost:8000/ npm run dev
```

Vite prints the address to open. Without `VITE_API_URL` the page asks its own address for `/api/`, where nothing answers, because the nginx part is missing here. Keep the `/` at the end.

## Change or update a package

Every build installs the same packages, because two lock files fix them. Edit the list, then make the lock file again, and commit both.

| Part | List you edit | Lock file |
|---|---|---|
| Backend | `backend/requirements.in` | `backend/requirements.txt` |
| Backend tests | `backend/requirements-dev.in` | `backend/requirements-dev.txt` |
| Web page | `frontend/package.json` | `frontend/package-lock.json` |

Backend, with [uv](https://docs.astral.sh/uv/) (`pip install uv`):

```bash
cd backend
uv pip compile requirements.in --universal --python-version 3.11 --generate-hashes -o requirements.txt
uv pip compile requirements-dev.in --universal --python-version 3.11 --generate-hashes -c requirements.txt -o requirements-dev.txt
```

The commands keep every version that is already in the lock file and add what is new. To move one package to its newest version, add `--upgrade-package <name>` to both commands. To move all of them, add `--upgrade`.

Web page: `npm install <name>` changes `package.json` and `package-lock.json` together.

## Check your change

| Check | Command | Where |
|---|---|---|
| Backend tests | `python -m pytest -q tests` | `backend/`, after `pip install -r requirements-dev.txt` |
| Type check | `npx tsc --noEmit -p tsconfig.app.json` | `frontend/` |
| Type check and build | `npm run build` | `frontend/` |
| Code style | `npm run lint` | `frontend/`. Reports 38 errors in the present code. |

GitHub runs the backend tests, the web page build and both image builds on every pull request (`.github/workflows/tests.yml`).

Name `tsconfig.app.json` in the type check. The main `tsconfig.json` lists no files, so `npx tsc --noEmit -p .` checks nothing.

The 66 backend tests:

| File in `backend/tests` | Tests | Covers |
|---|---|---|
| `test_config.py` | 6 | The backend refuses to start without its required settings |
| `test_database_url.py` | 3 | The database address always names the PostgreSQL driver the image installs |
| `test_embed.py` | 9 | `/embed` serves only signed-in, active users |
| `test_forward_auth.py` | 39 | The shared sign-in, its cookie, and where it may send people |
| `test_requirements_lock.py` | 5 | The lock files name every package with one version and its checksums |
| `test_seed.py` | 4 | The catalog, renamed tiles, icon files, and the upgrade of an older database |

## Good to know

- **The app catalog** is in `backend/seed.py`. To add a tile for everyone, add it there and put its icon in `frontend/public/logos`. Read [What a restart changes](app-tiles.md#what-a-restart-changes) first.
- **New database columns** need a line in `backend/migrate.py`, so that older databases get them too.
- **One backend process.** The image starts one worker on purpose. The number of database connections (40) is set for each process, and more workers could use up the connections of PostgreSQL.
- **Updates show at once.** nginx tells browsers not to keep the start page. Files under `/assets` can be kept for a year, because their names change with each build.
- **Published images.** `.github/workflows/publish-image.yml` builds both images after a push to `main`. It does not run the tests.

[Back to the README](../README.md)
