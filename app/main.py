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

OAUTH_FLOW_STEPS = (
    "Client requests <code>GET /</code>. Server returns a public page.",
    'When user clicks "Sign in," server fetches <a href="https://auth0.com/docs/get-started/applications/configure-applications-with-oidc-discovery" target="_blank">OIDC discovery metadata</a> from OAuth server and redirects the client to <code>GET /default/authorize</code> on the OAuth server.',
    "When user signs in at OAuth server, OAuth server redirects client to <code>GET /auth/callback</code> on app server.",
    "App server requests <code>POST /default/token</code>, verifies the token's signature, and then stores user data (from the token) in the session cookie.",
    "Client requests <code>GET /</code> (with session cookie). Server returns a private page.",
)


def build_oauth_flow_steps_html(current_step: int) -> str:
    """Render the OAuth flow as a bulleted list with the active step bolded."""
    items = []
    for idx, step_html in enumerate(OAUTH_FLOW_STEPS):
        if idx == current_step:
            items.append(f'<li>🧑 <strong>{step_html}</strong></li>')
        else:
            items.append(f"<li>{step_html}</li>")
    items_html = "".join(items)
    return f"<h2>OAuth flow steps</h2><ul>{items_html}</ul>"


def build_html_doc(content_html: str, current_step_idx: int) -> str:
    """
    Quick-and-dirty helper function that injects the specified HTML, as is, into the `<body />`
    section of an HTML document and returns the result.
    """

    oauth_flow_steps_html = build_oauth_flow_steps_html(current_step_idx)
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
                <details>
                    <summary>Show/hide suggestions</summary>
                    <ul>
                        <li>Open DevTools and view the cookies for this domain.</li>
                        <li>Open your terminal and view the console output of both this FastAPI app server and the OAuth server.</li>
                    </ul>
                </details>
                <details>
                    <summary>Show/hide OAuth flow steps</summary>
                    {oauth_flow_steps_html}
                </details>
                </blockquote>
                <main>
                    {content_html}
                </main>
            </body>
        </html>
    """

@app.get("/", response_class=HTMLResponse)
async def home(request: Request) -> str:
    user = request.session.get("user")
    content_html = ""
    if user is None:
        current_step_idx = 0
        content_html += """
            <p>You are not signed in.</p>
            <p><a href="/login">Sign in</a></p>
        """
    else:
        current_step_idx = len(OAUTH_FLOW_STEPS) - 1
        identifier: str = html.escape(user.get('preferred_username', user.get('sub', 'user')))
        claims: str = html.escape(json.dumps(user, indent=2))
        content_html += f"""
            <p>Signed in as <strong>{identifier}</strong>.</p>
            <pre>{claims}</pre>
            <p><a href="/logout">Sign out</a></p>
        """

    return build_html_doc(content_html=content_html, current_step_idx=current_step_idx)


@app.get("/login")
async def login(request: Request) -> RedirectResponse:
    redirect_uri = request.url_for("auth_callback")
    return await oauth.mock.authorize_redirect(request, redirect_uri)


@app.get("/auth/callback", name="auth_callback")
async def auth_callback(request: Request) -> RedirectResponse:
    token = await oauth.mock.authorize_access_token(request)
    user = token.get("userinfo")
    if user is None:
        raise HTTPException(status_code=401, detail="The OAuth server did not return an ID token")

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
