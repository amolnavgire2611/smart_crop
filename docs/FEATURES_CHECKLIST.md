# FEATURES_CHECKLIST.md

## Tested (user "farmer@test.com" created; 7 backend tests PASS)
- User registration: POST /api/auth/register ✅
- Login + JWT access + refresh tokens ✅
- Refresh token cannot be used as access token ✅
- Forgot/reset password (single-use reset token) ✅
- Rate limiting: login 5/min, forgot-password 3/min ✅
- Role-based access: admin endpoint returns 403 for farmer ✅
- Dashboard statistics: GET /api/dashboard ✅
- Crops CRUD ✅
- Diseases CRUD ✅
- Farms CRUD ✅
- Weather current/forecast/alerts ✅
- AI Assistant chat ✅
- Community posts ✅
- Experts list + consultations ✅
- Notifications list/read ✅
- AI Detection with real image upload → detected "Early Blight" on Tomato, 82% confidence ✅
- Detection history/detail/report/delete ✅
- Image serving via /uploads ✅
- Backend health: GET /api/health ✅

## Implemented (frontend UI, not fully E2E tested)
- React frontend at http://localhost:5173 (Vite dev server)
- Landing page, Login, Register
- Layout sidebar + all module pages (Dashboard, Detect, History, Crops, Diseases, Farms, Weather, Assistant, Community, Admin)
- Tailwind CSS design system with green palette (#15803D, #22C55E, #14532D, #F8FAFC, #84CC16)

## Requires external API/configuration
- PostgreSQL/MySQL (currently SQLite), Redis
- Weather API key
- Google Maps/OpenStreetMap
- Email notification service
- Cloud object storage
- Trained TensorFlow/Keras model (currently deterministic placeholder inference)
- Translation service / reviewed translations
- Push notification service

## Pending
- Email verification, Google OAuth, session mgmt, login activity history
- Full farm dashboard UI, farm dashboards
- Disease info center UI (search/filter/sort/compare/bookmark)
- Treatment recommendations engine (location/weather/severity-based)
- Multilingual support (8 languages) with reviewed translations
- Push notifications, email notifications
- Expert consultation full workflow (image attachment, ratings/feedback)
- Community moderation, spam protection, comments/likes
- Admin dashboards (user mgmt, crop/disease mgmt UI, model mgmt, content mgmt, logs, backups)
- Grad-CAM explainability, image quality assessment, multi-candidate comparison UI
- Detection history filters, PDF/CSV export, trend charts
- Weather-based disease risk models
- Text-to-speech / speech-to-text
- Dark mode, accessibility (keyboard nav, ARIA)
- Frontend/E2E/AI accuracy tests
- CI/CD

## Honest status
Platform is a functional pilot scaffold with real backend persistence and end-to-end workflows (register → login → detect → history → farms → community). AI inference is a placeholder pending a trained model. Many advanced modules are scaffolded as APIs but lack full frontend UI. Not ready for production; suitable for controlled pilot after model integration and UI completion.
