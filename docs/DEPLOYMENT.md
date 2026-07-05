# Deployment Guide — AI Budget Planning Agent

## Architecture
- **Frontend** → Vercel (free)
- **Backend**  → Render (free)
- **Database** → Render PostgreSQL or PlanetScale MySQL (free tier)
- **AI**       → Gemini API (free tier)

---

## Part 1: Deploy Backend to Render

### Step 1 — Push to GitHub
1. Go to https://github.com → Click "New repository"
2. Name it: `ai-budget-planner`
3. Set to Public → Click "Create repository"

Then run in terminal (inside the project root):
```
git init
git add .
git commit -m "Initial commit — AI Budget Planning Agent"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/ai-budget-planner.git
git push -u origin main
```

### Step 2 — Create Render Web Service
1. Go to https://render.com → Sign up / Login
2. Click **"New +"** → **"Web Service"**
3. Connect your GitHub account → Select `ai-budget-planner` repo
4. Fill in:
   - **Name**: `ai-budget-planner-api`
   - **Root Directory**: `backend`
   - **Runtime**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - **Plan**: Free

### Step 3 — Add Environment Variables on Render
In your Render service → **Environment** tab → Add:

| Key | Value |
|-----|-------|
| `USE_SQLITE` | `true` (or use Render's PostgreSQL) |
| `SECRET_KEY` | Generate a random 32-char string |
| `ALGORITHM` | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60` |
| `GEMINI_API_KEY` | Your Gemini API key |
| `APP_ENV` | `production` |
| `FRONTEND_URL` | Your Vercel URL (add after frontend deploy) |
| `USE_OLLAMA` | `false` (Ollama can't run on Render free tier) |

### Step 4 — Deploy
Click **"Create Web Service"** → Render builds and deploys automatically.

Your backend URL will be: `https://ai-budget-planner-api.onrender.com`

---

## Part 2: Deploy Frontend to Vercel

### Step 1 — Update the API URL
Edit `frontend/.env.production`:
```
VITE_API_BASE_URL=https://ai-budget-planner-api.onrender.com
```

Also update `frontend/vite.config.js` — add env variable support:
The proxy only works locally. In production, axios uses VITE_API_BASE_URL.

### Step 2 — Deploy to Vercel
1. Go to https://vercel.com → Sign up / Login with GitHub
2. Click **"Add New Project"**
3. Import your `ai-budget-planner` GitHub repo
4. Fill in:
   - **Framework Preset**: `Vite`
   - **Root Directory**: `frontend`
   - **Build Command**: `npm run build`
   - **Output Directory**: `dist`
5. Add Environment Variable:
   - `VITE_API_BASE_URL` = `https://ai-budget-planner-api.onrender.com`
6. Click **"Deploy"**

Your app will be live at: `https://ai-budget-planner.vercel.app`

### Step 3 — Update CORS on Render
Go back to Render → Environment Variables → Update:
```
FRONTEND_URL = https://ai-budget-planner.vercel.app
```
Then click **"Manual Deploy"** to redeploy with the new CORS setting.

---

## Part 3: Database for Production

### Option A — Keep SQLite (simplest, fine for demo/portfolio)
Set `USE_SQLITE=true` on Render. Data resets on each deploy but works fine.

### Option B — Render PostgreSQL (recommended)
1. On Render → **"New +"** → **"PostgreSQL"**
2. Create a free PostgreSQL database
3. Copy the **Internal Database URL**
4. Install asyncpg: add `psycopg2-binary==2.9.9` to requirements.txt
5. Set environment variables:
   - `USE_SQLITE` = `false`
   - `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD` from the connection string

---

## Quick Deploy Checklist

- [ ] GitHub repo created and code pushed
- [ ] Render web service created with correct settings
- [ ] All environment variables set on Render
- [ ] Backend deployed and `/health` returns `{"status":"ok"}`
- [ ] Vercel project created and frontend deployed
- [ ] `VITE_API_BASE_URL` set to Render URL on Vercel
- [ ] `FRONTEND_URL` set to Vercel URL on Render
- [ ] Test: Register → Profile → Generate Budget → AI Chat

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| Render build fails | Check `requirements.txt` — remove `passlib` if present |
| CORS error in browser | Set `FRONTEND_URL` on Render to exact Vercel URL |
| 500 error on budget generate | Check `GEMINI_API_KEY` is set correctly on Render |
| Frontend shows blank page | Check `VITE_API_BASE_URL` is set on Vercel |
| Ollama not working on Render | Set `USE_OLLAMA=false` — Ollama needs local GPU/CPU |
