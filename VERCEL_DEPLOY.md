# 🚀 Deploying ARGUS to Vercel

## Architecture

ARGUS is deployed as a **monorepo** on Vercel:

- **Frontend** → React app built by Vite, served as static files
- **Backend** → Flask API deployed as a Python serverless function at `/api/*`
- **Database** → PostgreSQL (SQLite won't persist on Vercel's ephemeral filesystem)

## Prerequisites

1. [Vercel account](https://vercel.com/signup)
2. [Vercel CLI](https://vercel.com/docs/cli) (`npm i -g vercel`)
3. A PostgreSQL database (see options below)

---

## Step 1: Set Up a PostgreSQL Database

Vercel doesn't persist SQLite files. You need a cloud PostgreSQL database. Options:

| Service | Free Tier | Setup |
|---------|-----------|-------|
| **Vercel Postgres** | 1 GB storage | [vercel.com/storage/postgres](https://vercel.com/storage/postgres) — one-click from dashboard |
| **Neon** | 512 MB storage | [neon.tech](https://neon.tech) — serverless Postgres |
| **Supabase** | 500 MB storage | [supabase.com](https://supabase.com) — full Postgres + extras |

After creating your database, copy the **connection string** (looks like `postgresql://user:password@host:5432/dbname`).

## Step 2: Set Environment Variables

In the Vercel dashboard → Your Project → **Settings → Environment Variables**, add:

```
SECRET_KEY          = <generate: python3 -c "import secrets; print(secrets.token_hex(32))">
JWT_SECRET_KEY      = <generate: python3 -c "import secrets; print(secrets.token_hex(32))">
DATABASE_URL        = <your PostgreSQL connection string>
LLM_PROVIDER        = demo
CORS_ORIGINS        = https://<your-project>.vercel.app,http://localhost:5173
FLASK_ENV           = production
```

## Step 3: Deploy

### Option A: Git-based (recommended)

1. Push your repo to GitHub/GitLab/Bitbucket
2. Go to [vercel.com/new](https://vercel.com/new)
3. Import your repository
4. Vercel auto-detects the project config
5. Click **Deploy**

### Option B: CLI deploy

```bash
# Login to Vercel
vercel login

# Deploy (preview)
vercel

# Deploy to production
vercel --prod
```

## Step 4: Seed the Database

After deployment, run the seed script to populate demo data:

```bash
# Set DATABASE_URL locally to match your Vercel Postgres
export DATABASE_URL="postgresql://user:pass@host:5432/dbname"

# Run the seed script
cd backend
python3 seed.py
```

Or use Vercel's serverless environment:

```bash
vercel env pull .env.local
cd backend
python3 seed.py
```

## Step 5: Verify

1. Visit `https://<your-project>.vercel.app`
2. Log in with demo credentials:
   - **Admin:** `admin@example.com` / `password123`
   - **Investigator:** `investigator@example.com` / `password123`

---

## Project Structure for Vercel

```
argus/
├── api/
│   ├── index.py              # Flask entrypoint (Vercel serverless function)
│   └── requirements.txt      # Python dependencies for Vercel build
├── backend/
│   ├── app/                  # Flask application code
│   ├── seed.py               # Database seeder
│   └── run.py                # Local dev entry point
├── frontend/
│   ├── src/                  # React source
│   ├── dist/                 # Built frontend (served by Vercel)
│   └── package.json
├── vercel.json               # Vercel project config
├── .python-version           # Python 3.12 for Vercel
└── .env.example              # Environment template
```

## How It Works

1. Vercel builds the React frontend → outputs to `frontend/dist/`
2. Vercel installs Python deps from `api/requirements.txt`
3. `/api/*` routes → Python serverless function → Flask app
4. All other routes → `frontend/dist/` (React SPA with client-side routing)

## Important Notes

- **File uploads**: Vercel serverless functions have ephemeral storage. Uploaded files will be lost when the function instance recycles. For production, use cloud storage (S3, Vercel Blob, etc.).
- **Database**: Must use PostgreSQL. SQLite won't persist on Vercel.
- **Cold starts**: First request may take a few seconds as the function warms up.
- **Function timeout**: Default 60 seconds max duration (configurable in `vercel.json`).

## Local Development (unchanged)

```bash
# Backend
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python run.py

# Frontend (separate terminal)
cd frontend
npm install
npm run dev
```
