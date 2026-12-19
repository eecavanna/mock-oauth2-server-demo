# mock-oauth2-server-demo

This repository contains a Docker Compose file that can be used to
**demonstrate an OAuth login flow** that takes place completely **locally**;
without the use of a real OAuth provider (e.g. Google Cloud) and its client secrets.

In this demo, the OAuth provider will be an instance of [mock-oauth2-server](https://github.com/navikt/mock-oauth2-server) and the dependent application will be a FastAPI app.

## Run the demo

Install [docker compose](https://docs.docker.com/compose/) if it's not already installed. Then, spin up the Docker Compose stack by running:

```sh
docker compose up
```

Once the Docker Compose stack is running, open your web browser and visit the application's "Sign In" page, at: <http://localhost:8000>. Once on that page, click the "Sign in" button.

<!-- TODO: Insert Mermaid diagram depicting OAuth flow. -->

Once you click the "Sign in" button (which points to the application's `/login` route),
the web server will redirect your web browser to a web page hosted by the OAuth server.

The title of this web page is "Mock OAuth2 Server Sign-in". This web page is analogous
to the login page of a real OAuth provider (a page that says "Sign into Google"). In the
username field, enter `bob` (or whatever). You can leave the large textarea empty
(or enter any JSON value you want into it). Then, click the "Sign-in" button.

Finally, your web browser will once again show <http://localhost:8000>; but, unlike before,
you will see the private content that only logged-in users see. If you entered any JSON
value in the large text area on the "Sign-in" page, it will be present in the JSON blob
on this new page.

You can log out by clicking the "Sign out" button on that page. That will take you
back to the public version of that page (i.e. <http://localhost:8000>), where you
can start the process all over again (if you want).

> [!TIP]
> Check out the cookies in your web browser as you go through the steps above.

Once you're totally done demonstrating this (to yourself or someone else),
you can spin down the stack by either pressing `^C` (if your terminal is
attached to the container output) or running `$ docker compose down`.
