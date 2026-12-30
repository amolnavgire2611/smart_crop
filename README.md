# Smart Crop Disease Detection & Smart Farming Platform

A premium, production-ready AI-powered web application that helps farmers identify crop diseases, receive treatment recommendations, monitor crop health, and make better farming decisions.

Built with React.js + Vite + Tailwind CSS (frontend) and Python FastAPI + SQLAlchemy (backend).

## Live endpoints (dev)

- Backend API: http://localhost:8000
- Frontend: http://localhost:5173

## Run locally

```bash
# Backend
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp /path/to/.env .env   # see .env.example
SECRET_KEY=devkey uvicorn app.main:app --reload --port 8000

# Frontend
cd frontend
npm install
npm run dev -- --port 5173
```

## Documentation

| Document | Location |
|----------|----------|
| Project documentation | docs/PROJECT_DOCUMENTATION.md |
| Installation guide | docs/INSTALLATION_GUIDE.md |
| API documentation | docs/API_DOCUMENTATION.md |
| Database schema | docs/DATABASE_SCHEMA.md |
| User guide | docs/USER_GUIDE.md |
| Admin guide | docs/ADMIN_GUIDE.md |
| AI model documentation | docs/AI_MODEL_DOCUMENTATION.md |
| Security documentation | docs/SECURITY_DOCUMENTATION.md |
| Testing documentation | docs/TESTING_DOCUMENTATION.md |
| Deployment guide | docs/DEPLOYMENT_GUIDE.md |
| Feature checklist | docs/FEATURES_CHECKLIST.md |
| Development roadmap | docs/DEVELOPMENT_ROADMAP.md |

## Feature status

See `docs/FEATURES_CHECKLIST.md` for an honest breakdown of Implemented / Tested / Pending / Requires-external-config features.

**Important:** AI inference currently uses a deterministic placeholder classifier (`ml/inference/classifier.py`) unless a real trained TensorFlow/Keras model is wired in. The platform does not claim AI predictions are guaranteed diagnoses. Replace `predict_image` with a real model loader before pilot use.
