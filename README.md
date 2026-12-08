# Django IAM / Employee Management Demo

A restored portfolio adaptation of a July 2024 Django project. The original implemented OpenID Connect integration with an organization-provided identity provider, protected employee/job CRUD pages, SQL Server models and an announcements integration. This restoration replaces unavailable services with a local Keycloak realm, SQLite and explicitly synthetic announcements. New security hardening and tests are restoration work, not claims about the 2024 implementation.

## Architecture
Browser → Django → Keycloak authorization-code flow (PKCE S256, state, nonce) → Django callback → verified identity → server-side session → protected employee/job pages.

Keycloak is free and open source; no hosted account or subscription is required. GitHub hosts source and CI, not the running Django server. The local demo uses loopback HTTP; do not expose it to the internet. Only create trusted demo users in the realm: all authenticated users can read and modify synthetic records, just as in the original. This is not a production HR system or a complete RBAC implementation. Local logout does not terminate the Keycloak SSO session.

## Windows PowerShell setup

Prerequisites: Python 3.12 or 3.13 and Docker Desktop running.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(64))"
```

Copy the generated value into `DJANGO_SECRET_KEY` in `.env`. Generate another password using the same command and use it for the Keycloak bootstrap administrator:

```powershell
$env:KC_BOOTSTRAP_ADMIN_PASSWORD = Read-Host 'Enter generated Keycloak admin password'
docker run -d --name iam-keycloak -p 127.0.0.1:8081:8080 -e KC_BOOTSTRAP_ADMIN_USERNAME=admin -e KC_BOOTSTRAP_ADMIN_PASSWORD -v iam-keycloak-data:/opt/keycloak/data quay.io/keycloak/keycloak:26.8.2-3 start-dev
Remove-Item Env:KC_BOOTSTRAP_ADMIN_PASSWORD
```

1. Open http://127.0.0.1:8081 and sign in to the administration console.
2. Create realm `iam-demo` (not the master realm). Keep user registration disabled.
3. Create an OpenID Connect client `iam-demo`. Enable Client authentication and Standard flow; disable Direct access grants, Implicit flow and service accounts. Save.
4. Set Valid redirect URIs to exactly `http://127.0.0.1:8000/oidc/callback/`. Set PKCE method to S256 under advanced settings. Keep RS256 signing.
5. In the client's Credentials tab copy the secret to `OIDC_CLIENT_SECRET` in `.env`.
6. Create a non-admin demo user in the realm, with a synthetic email and password. Set the password in Credentials; disable temporary password if desired. Complete any required actions when signing in.
7. Run:

```powershell
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py test
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

Open http://127.0.0.1:8000 (not localhost). Authenticate at Keycloak, then add a synthetic job and employee. Test sign-out and direct access to a protected URL. To restart Keycloak later: `docker start iam-keycloak`.

## Security and verification
- Environment configuration; no original corporate endpoints, secrets or database files included.
- Signed RS256 tokens, issuer/audience/expiration checks, nonce, state and PKCE; identity keyed by issuer + subject instead of email.
- Django CSRF protection, POST-only local logout, server-side sessions, protected views, foreign-key protection.
- HTTPS and secure cookies when debug is disabled; the provided Keycloak container is for local development only.
- CI checks and test cases for anonymous access, authenticated access, CSRF, subject mapping and job deletion protection.
- Python syntax compilation passed in the restoration environment. Dependency installation was blocked by DNS/network restrictions, so runtime tests and the actual Keycloak login have not yet been verified. CI and local setup must pass before claiming a functioning end-to-end demo.

## Publishing
Only publish if authorized to share the original source. Otherwise independently recreate the demo without proprietary code. Never upload the original ZIP, corporate records, `.env`, or client credentials. Rotate any exposed original credentials through their owner. Use a fresh repository; if previously committed, removing a secret from the latest commit does not remove it from history.

References: https://www.keycloak.org/getting-started/getting-started-docker and https://mozilla-django-oidc.readthedocs.io/en/stable/

## Identity Provider Integration

IAM Portal uses Keycloak as a self-hosted identity provider, replacing the original external corporate identity infrastructure from the 2024 implementation.

### Authentication Architecture

- OpenID Connect (OIDC)
- OAuth 2.0 Authorization Code Flow
- Confidential client authentication
- Required PKCE with S256
- RS256 token signature validation
- Issuer, audience and expiration validation
- Subject-based federated identity mapping
- Server-side session management
- Loopback-only identity provider deployment

### Integration Test Results

| Test | Result |
|---|---|
| Anonymous access protection | Passed |
| Invalid credentials rejection | Passed |
| Live OIDC authentication | Passed |
| Session persistence | Passed |
| Local logout | Passed |

All five baseline automated tests also passed.

### Current Limitations

- Fine-grained role-based access control is not yet implemented.
- Logout currently terminates the local application session only.
- Dedicated negative token-validation tests are pending.
- The application uses SQLite pending SQL Server integration.
- Keycloak runs in local development mode and is not intended for public production deployment.

### Restoration History

The original 2024 application integrated with an existing corporate identity provider. The 2026 restoration replaces unavailable infrastructure with a self-hosted Keycloak environment and introduces additional security controls and automated testing.