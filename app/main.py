import html
import json
import os

from authlib.integrations.starlette_client import OAuth
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from starlette.middleware.sessions import SessionMiddleware

issuer_url = os.getenv("MOCK_OAUTH_ISSUER", "http://localhost:8080/default").rstrip("/")
public_issuer_url = os.getenv("MOCK_OAUTH_PUBLIC_ISSUER")
authorize_url = f"{public_issuer_url.rstrip('/')}/authorize" if public_issuer_url else None
oauth = OAuth()
oauth.register(
    name="mock",
    client_id=os.getenv("OAUTH_CLIENT_ID", "local-demo"),
    client_secret=os.getenv("OAUTH_CLIENT_SECRET", "local-demo-secret"),
    server_metadata_url=f"{issuer_url}/.well-known/openid-configuration",
    authorize_url=authorize_url,
    client_kwargs={"scope": "openid profile email"},
)

app = FastAPI()
app.add_middleware(
    SessionMiddleware,
    secret_key=os.getenv("SESSION_SECRET", "local-demo-session-secret-change-me"),
    same_site="lax",
)


@app.get("/", response_class=HTMLResponse)
async def home(request: Request) -> str:
    user = request.session.get("user")
    if user is None:
        return '<h1>Local OAuth demo</h1><p><a href="/login">Sign in</a></p>'

    identity = html.escape(json.dumps(user, indent=2))
    return (
        '<h1>Local OAuth demo</h1>'
        f"<p>Signed in as {html.escape(user.get('preferred_username', user.get('sub', 'user')))}.</p>"
        f"<pre>{identity}</pre>"
        '<p><a href="/logout">Sign out</a></p>'
    )


@app.get("/login")
async def login(request: Request) -> RedirectResponse:
    redirect_uri = request.url_for("auth_callback")
    return await oauth.mock.authorize_redirect(request, redirect_uri)


@app.get("/auth/callback", name="auth_callback")
async def auth_callback(request: Request) -> RedirectResponse:
    token = await oauth.mock.authorize_access_token(request)
    user = token.get("userinfo")
    if user is None:
        raise HTTPException(status_code=401, detail="The provider did not return an ID token")

    request.session.clear()
    request.session["user"] = dict(user)
    return RedirectResponse(url="/", status_code=303)


@app.get("/logout")
async def logout(request: Request) -> RedirectResponse:
    request.session.clear()
    return RedirectResponse(url="/", status_code=303)
