# mock-oauth2-server-demo

A small FastAPI application demonstrating OpenID Connect login against
[mock-oauth2-server](https://github.com/navikt/mock-oauth2-server). The Compose
stack runs both services locally, so the demo does not need a real OAuth
provider or provider credentials.

## Run the demo

You need Docker with the Compose plugin. On Linux, add this entry to your host's
`/etc/hosts` file so that your browser can reach the same issuer hostname that
the application uses:

```text
127.0.0.1 host.docker.internal
```

Docker Desktop already resolves `host.docker.internal` on macOS and Windows.
Compose separately maps this name to the host gateway inside the application
container.

Start both services from this directory:

```sh
docker compose up --build
```

Open [http://localhost:8000](http://localhost:8000) and select **Sign in**.
The browser is redirected to the mock server's login page. Enter any username
and password, submit the form, and you will return to the application signed in
as that mock identity. The page shows the ID token's user claims. Select **Sign
out** to clear the local session and repeat the flow.

The application uses the OpenID Connect discovery document, Authorization
Code flow, and Authlib's ID-token validation. Its session middleware signs the
session cookie and keeps OAuth state for the callback. The mock provider is
available at [http://localhost:8080](http://localhost:8080) for inspection.

Stop the stack with `Ctrl-C`, or run `docker compose down` in another terminal.

> This is a local development demonstration, not production authentication.
> The client and session secrets in `compose.yaml` are placeholders; replace
> them and use HTTPS, secure cookie settings, and production secret management
> for any real application.
