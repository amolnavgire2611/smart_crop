# FEATURES_CHECKLIST.md

## Implemented & Tested
- Project folder structure (frontend/backend/ml/docs)
- Backend FastAPI with SQLAlchemy models (all core tables)
- Authentication: register/login with JWT, password hashing
- Role-based access (farmer/expert/admin) enforced on admin endpoints
- Dashboard stats (total/healthy/infected/percentage/recent)
- AI detection endpoint (image upload, validation, prediction, history, delete, report)
- Crops CRUD
- Diseases CRUD
- Farms CRUD
- Weather current/forecast/alerts (mocked data)
- AI assistant chat (general guidance, verified-data disclaimer)
- Notifications list/read
- Experts list + consultations
- Community posts
- Admin overview

## Implemented (not fully tested)
- Frontend React app with routing and all pages
- Landing page
- Responsive layout sidebar
- Detection upload form + results display
- History with delete
- Forms validation (basic)

## Pending
- Email verification, forgot/reset password, refresh tokens, Google auth, session management, login activity history
- Farm management full fields UI, farm dashboards
- Disease info center full UI (search/filter/sort/compare/bookmark)
- Treatment recommendations engine (location/weather/severity-based)
- Multilingual support (8 languages) with reviewed translations
- Push notifications, email notifications
- Expert consultation full workflow with images/ratings
- Community moderation, spam protection, comments/likes
- Admin dashboards (user mgmt, crop/disease mgmt UI, model mgmt, content mgmt, logs, backups)
- Grad-CAM explainability, image quality assessment, multi-candidate comparison UI
- Detection history filters, PDF/CSV export, trend charts
- Weather-based disease risk models
- Text-to-speech / speech-to-text
- Dark mode, accessibility (keyboard nav, ARIA)
- Tests (frontend/backend/AI/E2E)
- Docker, deployment config

## Requires external API/configuration
- PostgreSQL/MySQL (currently SQLite), Redis
- Weather API key
- Google Maps/OpenStreetMap
- Email notification service
- Cloud object storage
- Trained TensorFlow/Keras model (currently deterministic placeholder inference)
- Translation service / reviewed translations
- Push notification service

## Honest status
The platform is a functional pilot scaffold with real backend persistence and end-to-end workflows (register → login → detect → history → farms → community). AI inference is a placeholder pending a trained model. Many advanced modules are scaffolded as APIs but lack full frontend UI. Not ready for production; suitable for controlled pilot after model integration and UI completion.
EOF
echo done