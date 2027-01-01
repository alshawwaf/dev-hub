"""The /embed proxy serves only signed-in, active users."""
import httpx
import pytest
from starlette.websockets import WebSocketDisconnect

from db import models
from helpers import cookie, session_token
from routers import embed


@pytest.fixture
def proxied_app(user):
    row = models.Application(name="Proxied", url="https://proxied.lab.example.com", proxy_embed=True)
    user.session.add(row)
    user.session.commit()
    yield row
    user.session.delete(row)
    user.session.commit()


@pytest.fixture
def upstream(monkeypatch):
    """Stand in for the app; returns the requests that reached it."""
    seen = []

    def handler(request):
        seen.append(request)
        return httpx.Response(200, text="hello from the app")

    real = httpx.AsyncClient

    def fake(**kwargs):
        kwargs.pop("verify", None)
        return real(transport=httpx.MockTransport(handler), **kwargs)

    monkeypatch.setattr(embed.httpx, "AsyncClient", fake)
    return seen


def test_no_session(client, proxied_app, upstream):
    assert client.get(f"/embed/{proxied_app.id}/").status_code == 401
    assert client.post(f"/embed/{proxied_app.id}/x").status_code == 401
    # Unknown apps answer the same, so ids cannot be probed.
    assert client.get("/embed/999999/").status_code == 401
    assert upstream == []


def test_session_cookie(client, user, proxied_app, upstream):
    r = client.get(f"/embed/{proxied_app.id}/", headers=cookie(session_token(user.email)))
    assert r.status_code == 200 and r.text == "hello from the app"
    assert "cookie" not in upstream[0].headers


def test_cookie_after_sign_in_through_the_login_page(client, user, proxied_app, upstream):
    client.post("/auth/login", data={"username": user.email, "password": user.password})
    assert client.get(f"/embed/{proxied_app.id}/").status_code == 200


def test_bearer_token_is_accepted_but_not_passed_on(client, user, proxied_app, upstream):
    token = client.post("/auth/login", data={"username": user.email, "password": user.password}).json()["access_token"]
    client.cookies.clear()
    r = client.get(f"/embed/{proxied_app.id}/", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    assert "authorization" not in upstream[0].headers


def test_the_apps_own_authorization_still_goes_through(client, user, proxied_app, upstream):
    headers = {**cookie(session_token(user.email)), "Authorization": "Bearer for-the-app"}
    assert client.get(f"/embed/{proxied_app.id}/", headers=headers).status_code == 200
    assert upstream[0].headers["authorization"] == "Bearer for-the-app"


def test_expired_session(client, user, proxied_app, upstream):
    headers = cookie(session_token(user.email, minutes=-1))
    assert client.get(f"/embed/{proxied_app.id}/", headers=headers).status_code == 401


def test_inactive_user(client, proxied_app, inactive_user, upstream):
    headers = cookie(session_token(inactive_user.email))
    assert client.get(f"/embed/{proxied_app.id}/", headers=headers).status_code == 401
    assert upstream == []


def test_websocket_without_session(client, proxied_app):
    with pytest.raises(WebSocketDisconnect) as closed:
        with client.websocket_connect(f"wss://hub.lab.example.com/embed/{proxied_app.id}/ws"):
            pass
    assert closed.value.code == 1008


def test_websocket_with_session(client, user, proxied_app, monkeypatch):
    opened = []

    def refuse(target, **_):
        opened.append(target)
        raise OSError("no upstream in tests")

    monkeypatch.setattr(embed.websockets, "connect", refuse)
    with client.websocket_connect(f"wss://hub.lab.example.com/embed/{proxied_app.id}/ws",
                                  headers=cookie(session_token(user.email))):
        pass
    assert opened == ["wss://proxied.lab.example.com/ws"]
