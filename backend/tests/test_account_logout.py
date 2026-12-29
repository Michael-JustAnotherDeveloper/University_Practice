from http.cookies import SimpleCookie

from fastapi import Response
from config.config import CookieConfig
from routers.account import logout


async def test_logout_deletes_access_token_cookie():
    response = Response()

    result = await logout(response)

    assert result == {"message": "success"}
    cookie = SimpleCookie()
    cookie.load(response.headers["set-cookie"])
    access_token = cookie["access_token"]
    assert access_token.value == ""
    assert access_token["path"] == "/"
    assert access_token["max-age"] == "0"
    assert access_token["httponly"]
    assert access_token["samesite"] == "lax"


async def test_logout_uses_configured_secure_flag(monkeypatch):
    monkeypatch.setattr(CookieConfig, "secure", True)
    response = Response()

    await logout(response)

    cookie = SimpleCookie()
    cookie.load(response.headers["set-cookie"])
    assert cookie["access_token"]["secure"]
