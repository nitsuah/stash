---
up: "[[repos/skyview]]"
title: "skyview · FINAL_SETUP"
source: https://github.com/nitsuah/skyview/blob/main/docs/FINAL_SETUP.md
kind: repo-doc
repo: skyview
---

# SkyView Dynamics — Platform Setup

> 🧭 [skyview](../README.md) · [Features](./FEATURES.md) · [Roadmap](./ROADMAP.md) · [Tasks](./TASKS.md) · [Changelog](./CHANGELOG.md) · [Metrics](../METRICS.md) <!-- nav -->

This guide covers everything you need to do manually before the marketplace platform goes live. The code is already in place — these are the external accounts and configuration steps.

---

## 1. Neon (Database)

1. Sign up at **https://console.neon.tech** (free tier is fine to start)
2. Create a new project: `skyview-dynamics`
3. Copy the **Pooled connection string** (looks like `postgresql://user:pass@ep-xxx.aws.neon.tech/neondb?sslmode=require`)
4. Add it to Netlify env vars as `DATABASE_URL`
5. Run migrations once:
   ```bash
   DATABASE_URL="your-connection-string" node scripts/migrate.js
   ```
   The build does not run migrations. When a change adds a migration, run this against production **before** merging it, because Netlify deploys the functions on merge (migration 007 adds `users.session_version`, which every authenticated request reads).
6. Create your admin user directly in the DB:
   ```sql
   -- After running the migration, open the Neon SQL editor:
   UPDATE users SET role = 'admin' WHERE email = 'your@email.com';
   ```
   Or register through `/app/register` first, then promote in SQL.

---

## 2. Netlify Environment Variables

In **Netlify dashboard → your site → Site configuration → Environment variables**, add:

| Variable | Value | Where to get it |
|---|---|---|
| `DATABASE_URL` | Neon pooled connection string | Neon dashboard |
| `JWT_SECRET` | 32+ random chars | `node -e "console.log(require('crypto').randomBytes(32).toString('hex'))"` |
| `RESEND_API_KEY` | `re_...` | Resend dashboard (step 3 below) |
| `STRIPE_SECRET_KEY` | `sk_live_...` | Stripe dashboard (Phase 2) |
| `STRIPE_WEBHOOK_SECRET` | `whsec_...` | Stripe dashboard (Phase 2) |
| `GOOGLE_CLIENT_ID` | `....apps.googleusercontent.com` | Google Cloud Console (optional) |
| `GOOGLE_CLIENT_SECRET` | `GOCSPX-...` | Google Cloud Console (optional) |
| `PORTAL_SALT` | 32+ random chars | Generate like `JWT_SECRET`. Required only for client-portal file delivery (`api-portal`), and it must match the value used by `scripts/portal-token.js` |

See `.env.example` for the full list, including local-only variables.

### Client-portal file storage (Netlify Blobs)

Client deliverables are stored in a **private Netlify Blobs store named `portal-files`**, never under a published folder, and `api-portal` streams the bytes itself after checking the session. Nothing to provision: the store is created on first write and the function gets its credentials from Netlify automatically.

To upload deliverables (from your machine, not from the site):

1. Create a Netlify personal access token (User settings > Applications) and note the site ID (Site configuration > Site ID). Keep both out of git.
2. Upload, one `--file` per deliverable (jpg/png/webp/gif/mp4/mov/webm/pdf/zip):
   `NETLIFY_SITE_ID=<id> NETLIFY_AUTH_TOKEN=<token> node scripts/portal-upload.js --client wedding-johnson --project "Johnson Wedding" --delivered 2026-12-01 --file ./out/ceremony.jpg --title "Ceremony" --type photo`
3. Email the client a link: `PORTAL_SALT=<secret> node scripts/portal-token.js --client wedding-johnson` (the client id must be 1-64 letters, digits, `.`, `_` or `-`, and must match the `--client` used for the upload).
4. Demo: `... node scripts/portal-upload.js --seed-demo` copies the sample `private-assets/` files into a `demo` client, then `portal-token.js --client demo` makes a demo link.

Netlify Functions cap a response at about 20 MB streamed, so very large video files should be delivered another way (see `docs/CLIENT_PORTAL.md`).

---

## 3. Resend (Email)

1. Sign up at **https://resend.com**
2. Go to **Domains → Add Domain** → add `skyviewdynamics.com`
3. Add the DNS records Resend gives you (MX + DKIM + SPF) to your domain registrar
4. Wait for verification (usually < 1 hour)
5. Go to **API Keys → Create API Key** → copy the key
6. Add to Netlify as `RESEND_API_KEY`

Emails sent by the platform:
- Email verification on signup
- Operator approval / rejection
- Job alerts to nearby operators
- FAA cert expiry warnings (daily cron at 9am UTC)

---

## 4. Google OAuth (Optional)

To enable "Continue with Google" on the login and register pages:

1. Go to **https://console.cloud.google.com** → your project → **APIs & Services → Credentials**
2. Click **Create Credentials → OAuth 2.0 Client ID** (type: Web application)
3. Under **Authorized redirect URIs**, add:
   - `https://skyviewd.netlify.app/api/auth/google/callback`
   - `http://localhost:8888/api/auth/google/callback` (local dev)
4. Copy **Client ID** and **Client Secret** → add to Netlify as `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET`

If these env vars are absent, the Google button redirects to a 503 — everything else keeps working.

---

## 5. Turn on the Platform

You don't need to flip any flag. `config.js` no longer has the `platform` or `calendly` flags. Scheduling now lives in the platform, and the homepage hero and booking CTAs already link straight to `/app/register` (`?role=client` / `?role=operator`). The platform works once the DB is migrated and the env vars above are set.

---

## 6. Local Development

```bash
# Install deps
npm install
cd platform && npm install && cd ..

# Copy env file
cp .env.example .env
# → Fill in DATABASE_URL and JWT_SECRET at minimum

# Run migrations
node scripts/migrate.js

# Start everything (Netlify Functions + Vite dev server with proxy)
npm run dev
```

The marketing site is at `http://localhost:8888/`  
The platform app is at `http://localhost:8888/app/`  
API functions are at `http://localhost:8888/api/`

---

## 7. Creating an Admin Account

After registering normally via `/app/register`, run this in the Neon SQL editor:

```sql
UPDATE users SET role = 'admin', email_verified = true WHERE email = 'your-email@example.com';
```

The admin panel is at `/app/admin` — use it to approve operator certifications.

---

## Phase 2 Checklist (payments)

- [ ] Stripe account → enable **Connect** (for operator payouts)
- [ ] Set `STRIPE_SECRET_KEY` and `STRIPE_WEBHOOK_SECRET` in Netlify
- [ ] Complete the Stripe Connect onboarding flow in the operator profile (already wired in the DB schema)
- [ ] Nothing to uncomment. When a booking completes, `payoutAndInvoice()` in `netlify/functions/api-bookings.mjs` transfers the operator payout automatically, provided that operator has finished Connect onboarding.

---

## What's Already Deployed Automatically

| Thing | How |
|---|---|
| Netlify Functions | Auto-deployed on every push (directory: `netlify/functions/`) |
| React platform app | Built by `scripts/build.js` during Netlify build → `dist/app/` |
| Cert expiry cron | Runs daily at 9am UTC via `cron-cert-expiry.mjs` scheduled function |
| File storage | Netlify Blobs (no S3/R2 account needed) |
