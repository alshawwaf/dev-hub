"""Sign-in shared with the apps behind the hub: cookie, /auth/forward and `next`."""
import hashlib
from urllib.parse import parse_qs, urlsplit

import pytest

import config
import sso
from activity_log import excluded
from db import models
from helpers import cookie, session_token

APP_HEADERS = {"X-Forwarded-Proto": "https", "X-Forwarded-Host": "notes.lab.example.com",
               "X-Forwarded-Uri": "/page?a=1&b=2"}
APP_URL = "https://notes.lab.example.com/page?a=1&b=2"

HOSTILE = [
    "https://evil.example.net/",
    "https://lab.example.com.evil.example.net/",
    "https://evillab.example.com/",
    "https://notes.lab.example.com@evil.example.net/",
    "https://evil.example.net\\@notes.lab.example.com/",
    "https://evil.example.net\\.lab.example.com/",
    "https://evil.example.net%2f.lab.example.com/",
    "https://notes.lab.example.com\t.evil.example.net/",
    "//evil.example.net/",
    "/\\evil.example.net/",
    "javascript:alert(1)//.lab.example.com",
    "http://notes.lab.example.com/",
    "https://notes.lab.example.com:port/",
    "https://[bad.lab.example.com/",
    "",
]


def sign_in(client, user, **extra):
    return client.post("/auth/login", data={"username": user.email, "password": user.password, **extra})


def next_of(response):
    location = urlsplit(response.headers["location"])
    assert (location.scheme, location.netloc, location.path) == ("https", "hub.lab.example.com", "/login")
    return parse_qs(location.query).get("next", [None])[0]


def assert_sent_to_login(response):
    assert response.status_code == 302
    assert next_of(response) == APP_URL
    assert "x-forwarded-user" not in response.headers


# --- the cookie -----------------------------------------------------------------

def test_login_sets_parent_domain_cookie(client, user):
    r = sign_in(client, user)
    assert r.status_code == 200 and r.json()["access_token"]
    attrs = [a.strip().lower() for a in r.headers["set-cookie"].split(";")]
    assert attrs[0].startswith("devhub_session=")
    assert {"domain=.lab.example.com", "httponly", "secure", "samesite=lax", "path=/"} <= set(attrs)


@pytest.mark.parametrize("domain", ["", "localhost", "192.0.2.10"])
def test_cookie_is_host_only_without_a_usable_domain(client, user, monkeypatch, domain):
    monkeypatch.setattr(config, "DOMAIN", domain)
    assert "domain=" not in sign_in(client, user).headers["set-cookie"].lower()


def test_logout_clears_the_cookie(client, user):
    sign_in(client, user)
    assert client.get("/auth/forward", headers=APP_HEADERS).status_code == 200
    assert client.post("/auth/logout").status_code == 204
    assert_sent_to_login(client.get("/auth/forward", headers=APP_HEADERS))


def test_session_renewal_needs_the_bearer_token(client, user):
    token = sign_in(client, user).json()["access_token"]
    client.cookies.clear()
    assert client.post("/auth/session").status_code == 401
    assert client.post("/auth/session", headers={"Authorization": f"Bearer {token}"}).status_code == 204
    assert client.get("/auth/forward", headers=APP_HEADERS).status_code == 200


def test_api_key_cannot_become_a_session(client, user):
    raw = "devhub_" + user.password
    user.session.add(models.ApiKey(owner_id=user.id, name="t", scopes=["read", "write"], revoked=False,
                                   key_hash=hashlib.sha256(raw.encode()).hexdigest()))
    user.session.commit()
    auth = {"Authorization": f"Bearer {raw}"}
    assert client.get("/auth/me", headers=auth).status_code == 200
    r = client.post("/auth/session", headers=auth)
    assert r.status_code == 403 and "set-cookie" not in r.headers
    user.is_active = False
    user.session.commit()
    assert client.get("/auth/me", headers=auth).status_code == 401


# --- /auth/forward --------------------------------------------------------------

def test_forward_valid_cookie(client, user):
    r = client.get("/auth/forward", headers={**APP_HEADERS, **cookie(session_token(user.email))})
    assert r.status_code == 200
    assert r.headers["x-forwarded-user"] == user.email


def test_forward_missing_cookie(client):
    assert_sent_to_login(client.get("/auth/forward", headers=APP_HEADERS))


def test_forward_expired_token(client, user):
    token = session_token(user.email, minutes=-1)
    assert_sent_to_login(client.get("/auth/forward", headers={**APP_HEADERS, **cookie(token)}))


def test_forward_inactive_user(client, inactive_user):
    token = session_token(inactive_user.email)
    assert_sent_to_login(client.get("/auth/forward", headers={**APP_HEADERS, **cookie(token)}))


def test_forward_unknown_user_and_garbage(client):
    for token in (session_token("nobody@lab.example.com"), "garbage"):
        assert_sent_to_login(client.get("/auth/forward", headers={**APP_HEADERS, **cookie(token)}))


def test_forward_ignores_the_inner_http_hop(client):
    r = client.get("/auth/forward", headers={**APP_HEADERS, "X-Forwarded-Proto": "http"})
    assert next_of(r) == APP_URL


@pytest.mark.parametrize("headers", [
    {},
    {"X-Forwarded-Host": "evil.example.net", "X-Forwarded-Uri": "/"},
    {"X-Forwarded-Host": "lab.example.com.evil.example.net", "X-Forwarded-Uri": "/"},
    {"X-Forwarded-Host": "notes.lab.example.com@evil.example.net", "X-Forwarded-Uri": "/"},
])
def test_forward_drops_hostile_next(client, headers):
    r = client.get("/auth/forward", headers=headers)
    assert r.status_code == 302 and next_of(r) is None


def test_forward_uri_cannot_change_the_host(client):
    r = client.get("/auth/forward", headers={**APP_HEADERS, "X-Forwarded-Uri": "@evil.example.net/"})
    assert next_of(r) == "https://notes.lab.example.com/"


def test_forward_hub_url_and_missing_domain(client, monkeypatch):
    monkeypatch.setattr(config, "HUB_URL", "https://portal.lab.example.com")
    r = client.get("/auth/forward", headers=APP_HEADERS)
    assert r.headers["location"].startswith("https://portal.lab.example.com/login?next=")
    monkeypatch.setattr(config, "HUB_URL", "")
    monkeypatch.setattr(config, "DOMAIN", "")
    assert client.get("/auth/forward", headers=APP_HEADERS).status_code == 401


def test_forward_is_not_logged():
    assert excluded("/auth/forward")


# --- the two tokens are not interchangeable -------------------------------------

def test_session_token_is_not_an_api_token(client, user):
    auth = {"Authorization": f"Bearer {session_token(user.email)}"}
    assert client.get("/auth/me", headers=auth).status_code == 401
    assert client.post("/mcp", headers=auth, json={"jsonrpc": "2.0", "id": 1, "method": "ping"}).status_code == 401


def test_api_token_is_not_a_session_cookie(client, user):
    token = sign_in(client, user).json()["access_token"]
    client.cookies.clear()
    assert_sent_to_login(client.get("/auth/forward", headers={**APP_HEADERS, **cookie(token)}))


# --- sign-in --------------------------------------------------------------------

def test_login_returns_a_next_on_the_domain(client, user):
    assert sign_in(client, user, next=APP_URL).json()["next"] == APP_URL
    assert sign_in(client, user).json()["next"] is None


@pytest.mark.parametrize("url", HOSTILE)
def test_login_drops_hostile_next(client, user, url):
    r = sign_in(client, user, next=url)
    assert r.status_code == 200 and r.json()["next"] is None
    assert sso.safe_next(url) is None


def test_inactive_user_cannot_sign_in_or_use_a_token(client, user):
    token = sign_in(client, user).json()["access_token"]
    user.is_active = False
    user.session.commit()
    assert sign_in(client, user).status_code == 401
    assert client.get("/auth/me", headers={"Authorization": f"Bearer {token}"}).status_code == 401
