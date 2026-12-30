# API Documentation

Base URL (dev): http://localhost:8000

## Authentication
- POST /api/auth/register — register user (role default farmer)
- POST /api/auth/login — returns access_token + refresh_token
- POST /api/auth/refresh — exchange refresh token for access token
- POST /api/auth/logout — client-side: clear tokens
- POST /api/auth/forgot-password — issue single-use reset token (dev: logged to console)
- POST /api/auth/reset-password — reset password with token

Rate limits: login 5/min, forgot-password 3/min.

## Dashboard
- GET /api/dashboard — user stats (total/healthy/infected/%/recent)

## AI Detection
- POST /api/detection/predict — multipart file upload (jpg/jpeg/png/webp, <=10MB) + optional crop_hint
- GET /api/detection/history — user's detection history
- GET /api/detection/{id} — detail
- GET /api/detection/{id}/report — text report
- DELETE /api/detection/{id} — delete own record

## Crops
- GET/POST/PUT/DELETE /api/crops[/{id}] (admin for writes)

## Diseases
- GET/POST/PUT/DELETE /api/diseases[/{id}] (admin for writes)

## Farms
- GET/POST/PUT/DELETE /api/farms[/{id}] (owner only)

## Weather
- GET /api/weather/current?location=
- GET /api/weather/forecast?location= (7-day)
- GET /api/weather/alerts?location=

## Assistant
- POST /api/assistant/chat {message} — general guidance
- GET /api/assistant/history

## Notifications
- GET /api/notifications
- PUT /api/notifications/{id}/read

## Experts & Consultations
- GET /api/experts
- POST /api/consultations {expert_id, question}
- GET /api/consultations (own)

## Community
- GET/POST /api/community/posts

## Admin
- GET /api/admin/overview — requires role=admin
- GET /api/health

All mutating endpoints require a valid Bearer JWT from /api/auth/login.
