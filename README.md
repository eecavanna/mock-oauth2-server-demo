# mock-oauth2-server-demo

This repository contains a Docker Compose file that can be used to
**demonstrate an OAuth login flow** that takes place completely **locally**;
without the use of a real OAuth provider (e.g. Google Cloud) and its client secrets.

In this demo, the OAuth provider will be an instance of
[mock-oauth2-server](https://github.com/navikt/mock-oauth2-server) and
the dependent application will be a FastAPI app.

## Visualizing the authentication flow

Here's a sequence diagram depicting the various HTTP requests and responses that make up the
authentication flow.

<details>

<summary>Show/hide sequence diagram</summary>

```mermaid
sequenceDiagram
    autonumber
    participant Browser as Web browser
    participant App     as FastAPI App<br>(localhost:8000)
    participant OAuth   as mock-oauth2-server<br>(localhost:8080)

    Browser ->> App    : GET /
    App    -->> Browser: 200 OK ("Sign in" link to /login)

    Browser ->> App    : GET /login
    App     ->> OAuth  : GET http://mock-oauth2-server:8080/default/.well-known/openid-configuration
    OAuth  -->> App    : OIDC discovery metadata (token_endpoint, jwks_uri, etc.)
    App    -->> Browser: 302 Redirect to http://localhost:8080/default/authorize (with state, nonce, redirect_uri) + session cookie

    Browser ->> OAuth  : GET /default/authorize
    OAuth  -->> Browser: 200 OK ("Mock OAuth2 Server Sign-in" form)
    Browser ->> OAuth  : POST /default/authorize (username + optional claims JSON)
    OAuth  -->> Browser: 302 Redirect to http://localhost:8000/auth/callback?code=...&state=...

    Browser ->> App    : GET /auth/callback?code=...&state=... (with session cookie)
    App     ->> OAuth  : POST http://mock-oauth2-server:8080/default/token (code + client credentials)
    OAuth  -->> App    : access_token + signed id_token
    App     ->> OAuth  : GET http://mock-oauth2-server:8080/default/jwks
    OAuth  -->> App    : JWKS public keys
    Note over App      : Validate state, id_token signature, iss, aud, nonce & save claims in session cookie
    App    -->> Browser: 303 Redirect to / (updated session cookie)

    Browser ->> App    : GET / (with session cookie)
    App    -->> Browser: 200 OK (signed-in username, claims JSON, and "Sign out" link)
```

</details>

## Run the demo

Install [docker compose](https://docs.docker.com/compose/) if it's not already installed.
Then, spin up the Docker Compose stack by running:

```sh
docker compose up
```

Once the Docker Compose stack is running, open your web browser and visit the application's "Sign In" page, at: <http://localhost:8000>. Once on that page, click the "Sign in" button.

Once you click the "Sign in" button (which points to the application's `/login` route),
the web server will redirect your web browser to a web page hosted by the OAuth server.
The title of this web page is "Mock OAuth2 Server Sign-in". This web page is analogous
to the **login** page of a real OAuth provider (a page that says "Sign into Google").

In the username field, enter any name (e.g. `alice`, `bob`). In the large textarea below it,
enter the JSON object, `{"foo": "bar"}`. Finally, click the "Sign-in" button.
Your web browser will once again be at <http://localhost:8000>; but, unlike before,
the web page will show _private_ content (since you are logged in).

You can **log out** by clicking the "Sign out" button on that page. That will take you
back to the public version of that page (i.e. <http://localhost:8000>), where you
can start the process all over again (if you want).

> [!TIP]
> In case you want to experiment with the authorization flow more directly—without the use of the
> included FastAPI app—you can do so using Mock OAuth2 Server's built-in "OAuth2 Client Debugger"
> which you can access at: <http://localhost:8080/default/debugger>

Once you're totally done using the stack, you can spin it down by pressing `^C` (i.e. Control + C).

## Credits

1. I used [Water.css](https://watercss.kognise.dev) to style the web page without having to assign
   any classes to the HTML elements.
2. I used [mock-oauth2-server](https://github.com/navikt/mock-oauth2-server) as the Mock OAuth2
   Server.
3. **AI:** I used GitHub Copilot to bootstrap this project, used Antigravity to fix some bugs in the
   bootstrapped implementation, and then did some manual refinement of the web page aesthetics and
   documentation.
4. I got the emoji favicon from [favicon.io](https://favicon.io/emoji-favicons/wood).
