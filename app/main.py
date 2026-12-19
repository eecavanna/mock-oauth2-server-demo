import html
import json
import os
from pathlib import Path

from authlib.integrations.starlette_client import OAuth
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from starlette.middleware.sessions import SessionMiddleware

issuer_url = os.getenv("MOCK_OAUTH_ISSUER", "http://localhost:8080/default").rstrip("/")
public_issuer_url = os.getenv("MOCK_OAUTH_PUBLIC_ISSUER")
authorize_url = f"{public_issuer_url.rstrip('/')}/authorize" if public_issuer_url else None
oauth = OAuth()
oauth.register(
    name="mock",
    client_id=os.getenv("OAUTH_CLIENT_ID", "my-default-client-id"),
    client_secret=os.getenv("OAUTH_CLIENT_SECRET", "my-default-client-secret"),
    server_metadata_url=f"{issuer_url}/.well-known/openid-configuration",
    authorize_url=authorize_url,
    client_kwargs={"scope": "openid profile email"},
)

app = FastAPI()
app.add_middleware(
    SessionMiddleware,
    secret_key=os.getenv("SESSION_SECRET", "my-default-session-secret"),
    same_site="lax",
)

def build_html_doc(content_html: str) -> str:
    """
    Quick-and-dirty helper function that injects the specified HTML into the <body>...</body>
    section of an HTML document and returns the result.
    """

    return f"""
        <!doctype html>
        <html>
            <head>
                <meta charset="utf-8">
                <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/water.css@2/out/water.css">
                <title>Mock OAuth2 Server Demo</title>
            </head>
            <body>
                <h1>Mock OAuth2 Server Demo</h1>
                <blockquote>Suggestion: Open DevTools and look at the Cookies for this domain.</blockquote>
                {content_html}
            </body>
        </html>
    """

@app.get("/", response_class=HTMLResponse)
async def home(request: Request) -> str:
    user = request.session.get("user")
    content_html = ""
    if user is None:
        content_html += """
            <p><a href="/login">Sign in</a></p>
        """
    else:
        identifier: str = html.escape(user.get('preferred_username', user.get('sub', 'user')))
        claims: str = html.escape(json.dumps(user, indent=2))
        content_html += f"""
            <p>Signed in as <strong>{identifier}</strong>.</p>
            <pre>{claims}</pre>
            <p><a href="/logout">Sign out</a></p>
        """

    return build_html_doc(content_html=content_html)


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


@app.get("/favicon.ico", include_in_schema=False)
async def get_favicon() -> FileResponse:
    path_to_favicon = Path(__file__).with_name("favicon.ico")
    return FileResponse(path=path_to_favicon)
