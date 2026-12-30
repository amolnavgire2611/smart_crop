# Deployment Guide

## Frontend (Vercel/Netlify)
Build: `npm run build` → deploy `dist/` to Vercel/Netlify. Set `VITE_API_BASE_URL` to your backend URL.

## Backend (Render/Railway/AWS)
- Set env vars from `.env.example` (SECRET_KEY, DATABASE_URL=PostgreSQL, REDIS_URL, CORS_ORIGINS)
- Run: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- Add health-check: GET /api/health
- Add logging/monitoring; enable HTTPS

## Database
Use managed PostgreSQL in production. Run migrations before deploy. SQLite is dev-only.

## AI model
Deploy a separate inference service if the model is large; point `predict_image` at it.

## Docker
```bash
docker compose up --build
```
