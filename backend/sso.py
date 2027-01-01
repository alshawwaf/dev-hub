"""One sign-in for the apps behind the hub.

At login the hub sets a session cookie for the parent domain, so the browser also
sends it to <app>.<DOMAIN>. Traefik's forwardAuth asks GET /auth/forward about
every request to a protected app, and that endpoint reads the cookie.

Every app under the domain receives this cookie, so its token is deliberately
weaker than the hub's own bearer token: it is short-lived and carries its own
audience, which makes the hub's API reject it. It only opens /auth/forward and
the /embed proxy.
"""
import ipaddress
import re
from datetime import datetime, timedelta, timezone
from typing import Optional
from urllib.parse import quote, urlsplit

from jose import JWTError, jwt

import config
from db import models

COOKIE_NAME = "devhub_session"
AUDIENCE = "devhub-session"
ALGORITHM = "HS256"
SESSION_MINUTES = 60 * 8  # the open hub renews it hourly (AuthContext.tsx)

_HOST_RE = re.compile(r"[a-z0-9_-]+(\.[a-z0-9_-]+)*")
_MAX_NEXT = 4096


def is_active(user) -> bool:
    return user is not None and user.is_active is not False


def cookie_domain() -> Optional[str]:
    """".<DOMAIN>", or None (host-only cookie) when DOMAIN is unset or is a name a
    browser refuses as a cookie domain: a single label or an IP address."""
    if "." not in config.DOMAIN:
        return None
    try:
        ipaddress.ip_address(config.DOMAIN)
        return None
    except ValueError:
        return "." + config.DOMAIN


def set_session_cookie(response, user) -> None:
    token = jwt.encode(
        {"sub": user.email, "aud": AUDIENCE,
         "exp": datetime.now(timezone.utc) + timedelta(minutes=SESSION_MINUTES)},
        config.SECRET_KEY, algorithm=ALGORITHM,
    )
    response.set_cookie(COOKIE_NAME, token, max_age=SESSION_MINUTES * 60, path="/",
                        domain=cookie_domain(), secure=True, httponly=True, samesite="lax")


def clear_session_cookie(response) -> None:
    response.delete_cookie(COOKIE_NAME, path="/", domain=cookie_domain(),
                           secure=True, httponly=True, samesite="lax")


def user_from_cookie(conn, db):
    """The signed-in, active user behind the session cookie of a request or
    websocket, or None."""
    token = conn.cookies.get(COOKIE_NAME)
    if not token:
        return None
    try:
        claims = jwt.decode(token, config.SECRET_KEY, algorithms=[ALGORITHM], audience=AUDIENCE)
    except JWTError:
        return None
    # jose accepts a token that has no audience at all, e.g. the hub's bearer token.
    if claims.get("aud") != AUDIENCE or not claims.get("sub"):
        return None
    user = db.query(models.User).filter(models.User.email == claims["sub"]).first()
    return user if is_active(user) else None


def safe_next(url: Optional[str]) -> Optional[str]:
    """`url` if it is an https address on the parent domain, otherwise None. This is
    the only check on where a sign-in may lead (no open redirect). https only: the
    cookie is Secure, so a plain http address would just ask for a sign-in again."""
    if not url or not cookie_domain() or len(url) > _MAX_NEXT:
        return None
    # Browsers read a backslash as a slash and drop control characters, urlsplit
    # does not: refuse both instead of judging a different URL than the browser opens.
    if "\\" in url or any(ord(c) <= 32 or ord(c) == 127 for c in url):
        return None
    try:
        parts = urlsplit(url)
        host = parts.hostname or ""
        parts.port  # raises on a malformed port
    except ValueError:
        return None
    if parts.scheme != "https" or "@" in parts.netloc or not _HOST_RE.fullmatch(host):
        return None
    if host != config.DOMAIN and not host.endswith("." + config.DOMAIN):
        return None
    return url


def original_url(headers) -> str:
    """The address the visitor asked for, from Traefik's forwardAuth headers. Always
    https: when TLS ends in front of Traefik (Cloudflare Tunnel), and behind the
    frontend's nginx, X-Forwarded-Proto names the inner http hop."""
    host = headers.get("x-forwarded-host", "").strip().lower()
    uri = headers.get("x-forwarded-uri", "")
    return f"https://{host}{uri if uri.startswith('/') else '/'}"


def login_url(next_url: Optional[str] = None) -> Optional[str]:
    """The hub's login page, or None when neither HUB_URL nor DOMAIN is set."""
    base = config.HUB_URL or (f"https://hub.{config.DOMAIN}" if config.DOMAIN else "")
    if not base:
        return None
    target = safe_next(next_url)
    return f"{base}/login" + (f"?next={quote(target, safe='')}" if target else "")
