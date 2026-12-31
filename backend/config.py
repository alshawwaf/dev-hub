"""Settings read from the environment, in one place.

The required values have no fallback on purpose: a default in the source would be
the same on every install. Importing this module without them stops the process,
so a misconfigured deploy fails at startup with the name of the missing variable.
"""
import os


def _required(name: str) -> str:
    value = os.getenv(name) or ""
    if not value.strip():
        raise RuntimeError(
            f"{name} is not set. The backend does not start without it; "
            "see .env.example and the Configuration section of the README."
        )
    return value


# Signs the JWTs and is the source of the AES key in crypto.py.
SECRET_KEY = _required("SECRET_KEY")
# Password for the first admin. Only used while that user does not exist yet.
SUPERADMIN_PASSWORD = _required("SUPERADMIN_PASSWORD")

# Parent domain of the hub and its apps; empty when unset.
DOMAIN = (os.getenv("DOMAIN") or "").strip().strip(".").lower()
# Public address of the hub. Empty = https://hub.<DOMAIN>.
HUB_URL = (os.getenv("HUB_URL") or "").strip().rstrip("/")
