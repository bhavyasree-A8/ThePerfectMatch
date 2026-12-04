# ThePerfectMatch — Production Deployment Guide

This guide walks through deploying **ThePerfectMatch** for a controlled private beta (5–20 testers) using:

- **Frontend:** Cloudflare Pages (Next.js static export to `frontend/out`)
- **Backend:** Render Web Service (FastAPI + Uvicorn)
- **Database, Auth & Storage:** Supabase (PostgreSQL, Supabase Auth, private `resumes` Storage bucket)

> **Important:** Local development continues to run offline with SQLite (`DATABASE_URL=sqlite:///./theperfectmatch.db`), `AUTH_MODE=local_dev`, and `STORAGE_BACKEND=local`. Never copy your local SQLite database or personal uploaded resumes into production.

---

## 1. Required Accounts

Create free/starter accounts on:

1. **GitHub** (repository hosting for Render and Cloudflare Pages builds)
2. **Supabase** ([supabase.com](https://supabase.com)) — PostgreSQL, Auth, and private Storage
3. **Render** ([render.com](https://render.com)) — FastAPI backend hosting
4. **Cloudflare** ([dash.cloudflare.com](https://dash.cloudflare.com)) — Cloudflare Pages static frontend hosting

---

## 2. Supabase Project Creation

1. Sign in to Supabase and click **New project**.
2. Choose an organization, enter a project name (e.g., `theperfectmatch-beta`), set a strong **Database Password** (save it in a password manager), and select a region close to your testers and Render region.
3. Wait for the database and Auth services to finish provisioning.
4. From **Project Settings → API**, record:
   - **Project URL** (`https://<project-ref>.supabase.co`) → `SUPABASE_URL` & `NEXT_PUBLIC_SUPABASE_URL`
   - **anon / public key** → `NEXT_PUBLIC_SUPABASE_ANON_KEY` (public; safe for frontend)
   - **service_role key** → `SUPABASE_SERVICE_ROLE_KEY` (**secret; Render backend only**)
   - *(Only if your Supabase project signs legacy HS256 JWTs instead of modern ES256 JWKS)* **JWT Secret** → `SUPABASE_JWT_SECRET` (secret; Render backend only)

---

## 3. PostgreSQL Configuration

1. In Supabase, open **Connect** (top bar) or **Project Settings → Database → Connection string**.
2. Copy the **Session pooler** (recommended for IPv4 compatibility on Render) or **Direct** PostgreSQL URI:
   ```text
   postgresql://postgres.<project-ref>:<DB_PASSWORD>@aws-0-<region>.pooler.supabase.com:5432/postgres?sslmode=require
   ```
3. Note:
   - The backend ([config.py](file:///C:/Users/Bhavya/Downloads/projects/ThePerfectMatch/backend/app/core/config.py)) automatically normalizes `postgres://` and `postgresql://` to `postgresql+psycopg://`.
   - [database.py](file:///C:/Users/Bhavya/Downloads/projects/ThePerfectMatch/backend/app/core/database.py) enables `pool_pre_ping=True` for PostgreSQL connections.
   - Use **Session mode** (port `5432`) rather than Transaction mode (`6543`) for Alembic DDL migrations.

---

## 4. Authentication Configuration (Supabase Auth)

1. In Supabase, go to **Authentication → Providers → Email**:
   - Ensure **Email** provider is enabled.
   - For a fast 5–20 person private beta, review **Confirm email**:
     - Enabled (recommended for real invite emails): users click the verification link before signing in.
     - Optional: configure custom SMTP under **Project Settings → Auth → SMTP** if built-in email rate limits are reached.
2. Go to **Authentication → URL Configuration**:
   - **Site URL:** `https://<your-project>.pages.dev` (your Cloudflare Pages URL)
   - **Redirect URLs:** add:
     - `https://<your-project>.pages.dev/**`
     - `http://localhost:3000/**` (if testing Supabase Auth locally)
3. Backend verification:
   - FastAPI verifies incoming `Authorization: Bearer <jwt>` tokens via `SUPABASE_URL/auth/v1/.well-known/jwks.json` (`ES256`/`RS256`) and optionally `SUPABASE_JWT_SECRET` (`HS256`), validating `aud=authenticated` and `iss=<SUPABASE_URL>/auth/v1`.

---

## 5. Private Resume Storage & Row-Level Security (RLS)

1. Wait until **Step 9** has created the PostgreSQL tables via `alembic upgrade head`.
2. Open **Supabase → SQL Editor**, paste the contents of [backend/supabase_setup.sql](file:///C:/Users/Bhavya/Downloads/projects/ThePerfectMatch/backend/supabase_setup.sql), and run it.
3. This script:
   - Enables **RLS** on `alembic_version`, `candidate_profiles`, `resume_documents`, `jobs`, and `saved_jobs`, with **zero** `anon` or `authenticated` client policies (locks all tables completely from direct PostgREST clients).
   - Drops any legacy `authenticated` table or Storage policies and revokes direct `anon`/`authenticated` table grants on those five `public` tables (without altering `postgres`, `service_role`, or Supabase Auth `auth.*`).
   - Creates the **private** `resumes` bucket (`public = false`, `5242880` byte / 5 MB cap, PDF and DOCX MIME types only) with **no** client policies on `storage.objects`, denying direct client reads, uploads, or deletes.
4. **How backend & Supabase security work together:**
   - The frontend never calls PostgREST or Supabase Storage directly; it uses Supabase Auth only and calls FastAPI with a Bearer JWT.
   - FastAPI enforces owner isolation (`owner_id == current_user.user_id`) and talks to Supabase Storage via `SUPABASE_SERVICE_ROLE_KEY`.
   - Enabling RLS ensures no one holding the public `NEXT_PUBLIC_SUPABASE_ANON_KEY` can bypass FastAPI to read or modify tables or resume files via Supabase's public APIs.

---

## 6. Render Backend Deployment

The repository includes [render.yaml](file:///C:/Users/Bhavya/Downloads/projects/ThePerfectMatch/render.yaml) and [backend/start.sh](file:///C:/Users/Bhavya/Downloads/projects/ThePerfectMatch/backend/start.sh).

1. In Render, click **New + → Web Service** (or **Blueprint** using `render.yaml`) and connect your GitHub repository.
2. Configure the Web Service:
   - **Root Directory:** `backend`
   - **Runtime:** Python 3 (`PYTHON_VERSION=3.13.1`)
   - **Build Command:**
     ```bash
     pip install --upgrade pip && pip install -r requirements.txt
     ```
   - **Start Command:**
     ```bash
     bash start.sh
     ```
     (`start.sh` runs `alembic upgrade head`, idempotently seeds the 40 curated demo jobs via `python -m app.services.job_seed`, and starts `uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-8000}"`.)
   - **Health Check Path:** `/api/health`
3. Set all backend environment variables (Section 8) in **Render → Environment** before deploying.
4. Note the deployed Render service URL (e.g., `https://theperfectmatch-api.onrender.com`).

---

## 7. Cloudflare Pages Frontend Deployment

[frontend/next.config.ts](file:///C:/Users/Bhavya/Downloads/projects/ThePerfectMatch/frontend/next.config.ts) is configured with `output: "export"` and `images: { unoptimized: true }`. Dynamic job detail views use query strings (`/jobs/detail?id=...`) wrapped in `<Suspense>`, which export cleanly as static HTML files into `frontend/out/`.

1. In Cloudflare Dashboard, go to **Workers & Pages → Create → Pages → Connect to Git**.
2. Select your GitHub repository and configure:
   - **Framework preset:** `Next.js (Static HTML Export)` (or `None`)
   - **Root directory:** `frontend`
   - **Build command:**
     ```bash
     npm ci && npm run build
     ```
   - **Build output directory:** `out`
   - **Node.js version:** set `NODE_VERSION=22` (or `20.19+`) in Cloudflare Pages environment variables.
3. Add the three `NEXT_PUBLIC_*` variables (Section 8) in **Cloudflare Pages → Settings → Environment Variables** (both Production and Preview if used) **before** running the build—Next.js inlines `NEXT_PUBLIC_*` at build time.
4. Deploy and copy your Cloudflare Pages URL (e.g., `https://theperfectmatch.pages.dev`).
5. Return to **Render → Environment** and set `CORS_ORIGINS` to your exact Cloudflare Pages URL, then redeploy/restart Render. Also update **Supabase → Authentication → URL Configuration**.

---

## 8. Environment Variable Checklist

### Backend Variables (Render Only)

| Variable | Required | Value / Notes |
|---|---|---|
| `PYTHON_VERSION` | Yes | `3.13.1` |
| `APP_ENV` | Yes | `production` |
| `AUTH_MODE` | Yes | `supabase` |
| `STORAGE_BACKEND` | Yes | `supabase` |
| `DATABASE_URL` | Yes | Supabase PostgreSQL connection string (`?sslmode=require`) |
| `SUPABASE_URL` | Yes | `https://<project-ref>.supabase.co` |
| `SUPABASE_SERVICE_ROLE_KEY` | Yes | Supabase `service_role` secret key (**backend only**) |
| `SUPABASE_JWT_AUDIENCE` | Yes | `authenticated` |
| `SUPABASE_JWT_SECRET` | Optional | Only required if verifying legacy `HS256` tokens |
| `SUPABASE_STORAGE_BUCKET` | Yes | `resumes` |
| `CORS_ORIGINS` | Yes | Exact frontend origin(s), e.g. `["https://theperfectmatch.pages.dev"]` (never `*`) |
| `AI_PROVIDER` | Yes | `mock` |

### Frontend Variables (Cloudflare Pages Only)

| Variable | Required | Value / Notes |
|---|---|---|
| `NODE_VERSION` | Recommended | `22` |
| `NEXT_PUBLIC_API_URL` | Yes | Deployed Render backend URL (no trailing slash) |
| `NEXT_PUBLIC_SUPABASE_URL` | Yes | `https://<project-ref>.supabase.co` |
| `NEXT_PUBLIC_SUPABASE_ANON_KEY` | Yes | Supabase public `anon` key (**never** service-role key) |

---

## 9. Database Migrations (Safe Production Procedure)

Your local `backend/theperfectmatch.db` and `backend/uploads/` remain completely untouched.

1. Verify `DATABASE_URL` in Render points to your **empty** Supabase PostgreSQL database.
2. Run migrations from Render (`start.sh` runs this automatically on boot, or run manually from a Render Shell / CI with `DATABASE_URL` set):
   ```bash
   cd backend
   alembic upgrade head
   alembic current
   ```
   Expected head revision: `ddca17676570 (head)`.
3. Verify tables exist in Supabase **Table Editor** (`alembic_version`, `candidate_profiles`, `resume_documents`, `jobs`, `saved_jobs`).
4. Apply [backend/supabase_setup.sql](file:///C:/Users/Bhavya/Downloads/projects/ThePerfectMatch/backend/supabase_setup.sql) in the Supabase SQL Editor to enable RLS and create the private `resumes` bucket.

---

## 10. Curated Demo Job Seeding

`backend/start.sh` executes `python -m app.services.job_seed` automatically after migrations. It is **idempotent**:

- Inserts the 40 curated listings from `job_seed_data.py` if missing, or refreshes existing curated rows by `external_id`.
- Preserves all `verification_status="demo"` and `verified_at=None` provenance fields (never misrepresenting demo listings as live verified vacancies).
- Never deletes user profiles, resumes, or `saved_jobs`.

To verify counts in Supabase SQL Editor:
```sql
SELECT verification_status, COUNT(*) FROM public.jobs GROUP BY verification_status;
-- Expected: demo | 40
```

---

## 11. Custom Domain Configuration (Optional)

If attaching a custom domain (e.g., `app.yourdomain.com` on Cloudflare Pages and `api.yourdomain.com` on Render):

1. Update `CORS_ORIGINS` in Render to include the exact `https://app.yourdomain.com` origin.
2. Update `NEXT_PUBLIC_API_URL` in Cloudflare Pages to `https://api.yourdomain.com` and trigger a fresh Cloudflare Pages build.
3. Update **Site URL** and **Redirect URLs** in Supabase Auth URL Configuration.

---

## 12. Production Smoke Tests

After deploying both services:

1. **Health check:** `GET https://<render-url>/api/health` returns `200` with `{"status":"ok","api":"ok","database":"ok","environment":"production"}`.
2. **Landing page:** Open `https://<pages-url>/` and verify **Platform Connectivity** shows `Connected` for both FastAPI Backend and Database.
3. **Fail-closed auth:** Confirm `GET https://<render-url>/api/profile` and `GET https://<render-url>/api/jobs` without a Bearer token return `401`.
4. **Sign up & Sign in:** Create a test account on `/auth`, confirm email if enabled, and sign in.
5. **Resume upload & private download:** Upload a test PDF/DOCX on `/profile`, confirm structured parsing, edit a skill and save, then click **Download Original** and verify the file downloads via authenticated `GET /api/resumes/{id}/file`. Confirm in Supabase **Storage → `resumes`** that the bucket is private and unauthenticated object URLs return `400`/`401`/`404`.
6. **Owner isolation:** Sign up with a second test account in an incognito window; confirm Account B cannot view Account A's profile, resume ID, or saved jobs.
7. **Job discovery & match explanation:** Visit `/jobs`, test search/filters/sorting/pagination, save/unsave a job, inspect `/jobs?saved=true`, open `/jobs/detail?id=...`, verify the `Demo Dataset` label and official career URL (`rel="noopener noreferrer"`).

---

## 13. Rollback Procedure

- **Frontend (Cloudflare Pages):** Open **Deployments** in Cloudflare Pages, locate the previous working deployment, and click **Rollback to this deployment** (instant static rollback).
- **Backend (Render):** Open **Events / Deploys** in Render and click **Rollback** on the last healthy deploy, or revert the commit on GitHub and redeploy.
- **Database:** Prefer forward-fix migrations. Only downgrade a single step if strictly necessary and safe (`alembic downgrade <prior_revision>`), taking a Supabase database backup snapshot first.

---

## 14. Troubleshooting

- **CORS error in browser console:** Ensure `CORS_ORIGINS` on Render matches the exact Cloudflare Pages origin (`https://...pages.dev`, no trailing slash) and never uses `*`.
- **`401 Invalid authentication token` on API calls:** Confirm `SUPABASE_URL` on Render matches `NEXT_PUBLIC_SUPABASE_URL` on Cloudflare Pages, and `SUPABASE_JWT_AUDIENCE=authenticated`. If your Supabase project uses HS256 instead of ES256 JWKS, set `SUPABASE_JWT_SECRET`.
- **Resume upload returns `502 Bad Gateway`:** Verify `SUPABASE_SERVICE_ROLE_KEY` and `SUPABASE_STORAGE_BUCKET=resumes` on Render, and confirm the `resumes` bucket exists in Supabase Storage.
- **Frontend still points to `localhost:8000` or shows `Local Dev Mode`:** `NEXT_PUBLIC_*` variables are baked in at build time—set them in Cloudflare Pages Environment Variables and trigger a **new deployment** (`Clear cache and deploy site`).
- **Render Free tier cold starts:** Render Free services spin down after inactivity; the first `/api/health` or login API call may take ~30–50 seconds while waking up.
