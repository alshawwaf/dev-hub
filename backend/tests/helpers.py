from datetime import datetime, timedelta, timezone

from jose import jwt

import config
import sso


def session_token(email, *, minutes=5, **claims):
    """A session cookie value, signed with the test key."""
    exp = datetime.now(timezone.utc) + timedelta(minutes=minutes)
    return jwt.encode({"sub": email, "aud": sso.AUDIENCE, "exp": exp, **claims},
                      config.SECRET_KEY, algorithm=sso.ALGORITHM)


def cookie(value):
    return {"Cookie": f"{sso.COOKIE_NAME}={value}"}
