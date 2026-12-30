# Installation Guide

## Prerequisites
- Python 3.12+
- Node.js 18+ and npm
- (Production) PostgreSQL + Redis

## Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp /path/to/.env .env   # see .env.example
# Edit SECRET_KEY and DATABASE_URL for your environment
SECRET_KEY=devkey uvicorn app.main:app --reload --port 8000
```
The backend auto-creates SQLite tables on startup via SQLAlchemy. For PostgreSQL, set `DATABASE_URL` and ensure the database exists.

## Frontend
```bash
cd frontend
npm install
npm run dev -- --port 5173
```

## Docker (all-in-one)
```bash
docker compose up --build
```
Backend: http://localhost:8000
Frontend: http://localhost:5173

## Verify
```bash
curl http://localhost:8000/api/health
# => {"status":"ok"}
```
