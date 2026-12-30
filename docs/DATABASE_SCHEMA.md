# Database Schema

Core tables (SQLAlchemy models in `backend/app/models/models.py`):

| Table | Key columns |
|-------|-------------|
| users | id PK, email unique, hashed_password, full_name, role (farmer/expert/admin), is_active, created_at |
| user_profiles | id PK, user_id FK, phone, location, language |
| farms | id PK, user_id FK, name, location, area, soil_type, crop, sowing_date, harvest_date, irrigation_type, growth_stage |
| crops | id PK, name unique, description, growing_conditions, soil_requirements, irrigation, common_diseases, pests, prevention, harvesting, image_url |
| diseases | id PK, name unique, scientific_name, affected_crops, symptoms, causes, spread, prevention, treatment, image_url |
| detections | id PK, user_id FK, crop_name, disease_name, status, confidence, image_path, model_version, created_at |
| notifications | id PK, user_id FK, title, message, type, is_read, created_at |
| consultations | id PK, user_id FK, expert_id, question, response, status, created_at |
| community_posts | id PK, user_id FK, content, image_url, likes, created_at |

Relationships: user→profile (1:1), user→farms/detections/notifications/consultations (1:N). Cascades follow SQLAlchemy defaults; orphaned detection images are not auto-removed from disk in this release. Indexes should be added on email, user_id, created_at for production.
