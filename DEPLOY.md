# Deploying online (free): Render + Neon

The app runs on **Render** (free web service) and the database on **Neon** (free PostgreSQL).
You need: a GitHub account, a Render account and a Neon account (sign in to Render and Neon with GitHub).

## Step 1 - Confirm the source on GitHub
The working application is published in the existing repository:
https://github.com/dhruvvvsonii/ai-internship-recommendation-engine

After pushing an update, confirm the repository root contains `backend`, `frontend`, `database`,
`docs`, `README.md`, `DEPLOY.md`, and `.gitignore`. Local environments, `.env` files, and database
files are excluded by `.gitignore`.

## Step 2 - Create the database on Neon
1. Go to https://neon.com and sign up with GitHub.
2. Create a project: name `pmis`, Postgres version 16 or 17, region **AWS Asia Pacific (Singapore)** (closest to India).
3. On the project dashboard click **Connect**. Copy the connection string. It looks like
   `postgresql://user:password@ep-xxxx.ap-southeast-1.aws.neon.tech/neondb?sslmode=require`
4. Keep it safe - it contains your database password. Never put it in GitHub.

## Step 3 - Create the web service on Render
1. Go to https://render.com and sign up with GitHub.
2. Click **New +** -> **Web Service** -> choose your `pmis-recommender` repository
   (if it is not listed, click "Configure account" and give Render access to it).
3. Fill in the form:
   | Field | Value |
   |---|---|
   | Name | `pmis-recommender` (this becomes your link) |
   | Region | **Singapore** |
   | Branch | `main` |
   | Root Directory | `backend` |
   | Runtime / Language | **Python 3** |
   | Build Command | `pip install -r requirements-postgres.txt` |
   | Start Command | `uvicorn app.main:app --host 0.0.0.0 --port $PORT` |
   | Instance Type | **Free** |
4. Scroll to **Environment Variables** and add:
   | Key | Value |
   |---|---|
   | `DATABASE_URL` | the Neon connection string from Step 2 |
| `SECRET_KEY` | a strong random secret generated for this deployment; keep it in Render only |
   | `PYTHON_VERSION` | `3.11.9` |

The frontend is served by the same FastAPI service, so production requests use the same origin.
If you host the frontend separately, set `ALLOWED_ORIGINS` to its exact origin (for example,
`https://your-frontend.example.com`) in Render.
5. Click **Create Web Service** (or **Deploy Web Service**). The first build takes about 5 minutes.
6. When the log shows `Application startup complete` / "Your service is live", open the link at the top,
   e.g. `https://pmis-recommender.onrender.com`. The tables and the 88 sample internships are created automatically.
7. Test: register, fill the profile, open recommendations and skill gap. API docs: add `/docs` to the link.

## Updating the site later
Change files on GitHub (edit, or upload the new version and commit). Render redeploys automatically.

## Important things to know
- The free service **sleeps after 15 minutes without visitors**; the next visit takes about a minute to wake it up.
  **Before a viva or demo, open the link 2-3 minutes early.**
- The Neon free database also sleeps when idle and wakes up automatically in under a second.
- Your data stays in Neon even when Render sleeps or redeploys.

## If something goes wrong
| Problem | Fix |
|---|---|
| Build fails on a package | Check `PYTHON_VERSION` is `3.11.9`, then **Manual Deploy -> Clear build cache & deploy** |
| `Could not open requirements file` | Root Directory must be `backend` |
| `password authentication failed` / connection error | Copy the Neon connection string again into `DATABASE_URL` (no spaces or quotes) |
| Page shows `{"detail":"Not Found"}` | The `frontend` folder was not uploaded next to `backend` |
| Site takes long to open | It was sleeping - wait a minute and refresh |
