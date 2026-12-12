---
up: "[[repos/stash]]"
title: "stash · README"
source: https://github.com/nitsuah/stash/blob/main/backend/README.md
kind: repo-doc
repo: stash
---

# Backend API Examples

Reference implementations for REST APIs — JWT auth, ORM, validation, pagination.

## Services

| Directory | Language / Framework | ORM | Auth |
|-----------|---------------------|-----|------|
| [`flask/`](https://github.com/nitsuah/stash/tree/main/backend/flask) | Python / Flask | SQLAlchemy | JWT (PyJWT) |
| [`express/`](https://github.com/nitsuah/stash/tree/main/backend/express) | Node.js / Express | Sequelize | JWT (jsonwebtoken) |

Both cover the same surface area so patterns are directly comparable.

---

## Flask

**Docs:** https://flask.palletsprojects.com/

### Setup

```bash
pip install flask flask-sqlalchemy flask-jwt-extended marshmallow psycopg2-binary
```

### Environment variables

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `sqlite:///dev.db` | SQLAlchemy DB connection string |
| `JWT_SECRET` | *(required)* | Random 32+ char secret; startup fails if unset |
| `FLASK_ENV` | — | Set to `development` for debug mode |
| `APP_ENV` | — | `production` is treated like `FLASK_ENV=production` |
| `DEMO_EMAIL` | `user@example.com` | The single demo account email |
| `DEMO_LOGIN_ENABLED` | off | Demo login is enabled only when this is exactly `true` or `1` |
| `DEMO_PASSWORD` | `password` | Demo account password; the default is refused when the env is `production` |
| `PORT` | `8080` | Bind port |

### Quick start

```bash
# copy backend/.env.example to .env and export it, or inline:
DATABASE_URL=sqlite:///dev.db JWT_SECRET=dev-only-secret-change-me-0123456789 DEMO_LOGIN_ENABLED=true python backend/flask/app.py
```

### Endpoints

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| `POST` | `/auth/login` | — | Returns JWT access token |
| `GET` | `/auth/me` | Bearer | Current user profile |
| `GET` | `/users/` | Bearer | Paginated user list |
| `GET` | `/users/{id}` | Bearer | User detail |
| `GET` | `/items/` | Bearer | Paginated items (filter: status, owner_id) |
| `GET` | `/items/{id}` | Bearer | Item detail |
| `POST` | `/items/` | Bearer | Create item |
| `PATCH` | `/items/{id}` | Bearer | Update item (owner or admin only) |
| `DELETE` | `/items/{id}` | Bearer | Delete item (owner or admin only) |
| `GET` | `/health` | — | Health check |

---

## Express

**Docs:** https://expressjs.com/

### Setup

```bash
cd backend/express
npm install
```

### Environment variables

Same as Flask above — `DATABASE_URL`, `JWT_SECRET`, `NODE_ENV`, `PORT` — plus:

- `PGSSL_CA` — PEM string or file path for a custom database CA (Postgres TLS is verified by default).
- `PGSSL_REJECT_UNAUTHORIZED` — set to `false` to skip database certificate verification (logs a warning).
- `DEMO_EMAIL` — the single demo account email (default `user@example.com`).
- `DEMO_LOGIN_ENABLED` — the demo login is off unless this is exactly `true` or `1`. One startup line reports which.
- `DEMO_PASSWORD` — demo account password (default `password`); the default is refused when `NODE_ENV=production`.

### Quick start

```bash
cd backend/express
DATABASE_URL=sqlite::memory: JWT_SECRET=dev-only-secret-change-me-0123456789 DEMO_LOGIN_ENABLED=true node app.js
```

### Endpoints

Same surface as Flask — identical paths and behavior, different stack.

---

## Auth flow

```
POST /auth/login  {"email": "user@example.com", "password": "password"}
→ {"access_token": "eyJ...", "token_type": "bearer"}

GET /items/
Authorization: Bearer eyJ...
```

When enabled, demo login accepts `DEMO_PASSWORD` (default `"password"`) for the single `DEMO_EMAIL` account only (created on first use); other emails are rejected.
Replace the credential check in `login` with real password hashing (`bcrypt`).
