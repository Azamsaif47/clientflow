# ClientFlow

A self-hosted client project portal for freelancers and small agencies. Define deliverables, share progress, and collect approval decisions without losing the project context in an email thread.


![Application interface with optional fictional demonstration data](docs/overview.jpg)

## Features

- Private accounts with persistent project records and password-protected sessions.
- Project briefs, clients, target dates, active/paused/completed states, and search.
- Deliverables with planned, in-progress, review, approved, and changes-requested states.
- A private client link for each project, with owner-controlled link rotation.
- Client approval and revision feedback, recorded alongside shared project updates.
- Progress calculated from approved deliverables and a queue of outstanding reviews.
- JSON export of projects, deliverables, and updates, excluding access tokens.
- Server-rendered, responsive pages that work without JavaScript.

## Quick start

Requires Python 3.11+.

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Open **http://127.0.0.1:5058**, register an account, and create your first project. Data and the session secret persist in `instance/`, which is ignored by Git.

For optional fictional demo data:

```sh
python seed_demo.py
DEMO_MODE=1 python app.py
```

Visit `/demo` on the local server. The seed contains four fictional agency projects; it never runs automatically. Do not enable the demo login on a public deployment.

## Client review workflow

1. Create a project and add its deliverables.
2. Move a deliverable to **Ready for client review**.
3. Share the project's client link directly with the intended client.
4. The client approves or requests changes, adding feedback.
5. Their decision is recorded in the project updates. Revisions can be moved back into progress and resubmitted for review.

The client link grants view and decision access to that project. Replacing it revokes the old link. All project updates are client-visible. This app has no internal-notes feature and sends no email.

## Deployment

```sh
docker compose up --build
```

Docker binds localhost port 5058, uses Gunicorn as a non-root user, and persists SQLite in a named volume. For HTTPS behind a reverse proxy, set `COOKIE_SECURE=1`. `APP_DATA` changes the database/secret directory; `SECRET_KEY` can supply a managed secret; `PORT` changes the development port. For a direct Gunicorn deployment:

```sh
COOKIE_SECURE=1 gunicorn --bind 127.0.0.1:5058 --workers 1 --threads 4 app:app
```

## Tests and architecture

```sh
python -m unittest discover -s tests -v
```

Integration tests cover auth/CSRF, owner isolation, client approval, duplicate decisions, link revocation, status/date validation, HTML escaping, and export scope. GitHub Actions runs them on Python 3.11 and 3.13.

`app.py` owns project and approval workflows. `core.py` handles authentication, CSRF, SQLite connections, validation, and security headers. Jinja templates escape content and render the interface. Fonts are served locally. SQL parameters bind user-provided values.

## Current scope

Working MVP for one agency owner per account, with clients accessing individual projects through bearer links. It has no team invitations, file uploads, billing, password reset, email verification, or email delivery. Client decisions record the link holder's action, not a verified identity or legal signature. Use verified client authentication before collecting sensitive approvals. There is no versioned database migration system. Protect the data directory and back up SQLite using its backup API. A public deployment also needs TLS and trusted reverse-proxy request limits.

## History and assets

ClientFlow was implemented on **November 27, 2026**. Earlier retained commits are synthetic calendar entries from a previous contribution experiment; they are not evidence of prior-year development of this product.

Geist is included under the SIL Open Font License in `static/FONT-LICENSE.txt`. Demo records are defined in `seed_demo.py`.
