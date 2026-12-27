"""Single HR login that returns a signed, expiring token."""
import hashlib
import hmac
import time

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from . import config

bearer = HTTPBearer(auto_error=False)
LIFETIME = 8 * 60 * 60


def _sign(expires):
    return hmac.new(config.SECRET_KEY.encode(), str(expires).encode(), hashlib.sha256).hexdigest()


def login(username, password):
    ok_user = hmac.compare_digest(username.encode(), config.HR_USERNAME.encode())
    ok_password = hmac.compare_digest(password.encode(), config.HR_PASSWORD.encode())
    if not (ok_user and ok_password):
        raise HTTPException(401, "Wrong username or password")
    expires = int(time.time()) + LIFETIME
    return f"{expires}.{_sign(expires)}"


def require_hr(credentials: HTTPAuthorizationCredentials | None = Depends(bearer)):
    expires, _, signature = (credentials.credentials if credentials else "").partition(".")
    valid = expires.isdigit() and hmac.compare_digest(signature.encode(), _sign(expires).encode())
    if not valid or int(expires) < time.time():
        raise HTTPException(401, "Please log in")
