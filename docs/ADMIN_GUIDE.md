# Admin Guide

Admin role required for /api/admin/overview and write endpoints.

## User management
- View/search users via DB; activate/deactivate by setting is_active.
- Manage roles in the users table.

## Crop management
POST/PUT/DELETE /api/crops — add/edit/delete crops and images.

## Disease management
POST/PUT/DELETE /api/diseases — maintain the disease database with symptoms, causes, prevention, treatment.

## AI model management
Track model_version on each detection. Replace the placeholder classifier with a trained model and bump MODEL_VERSION.

## Content management
- Farming articles / announcements / FAQs (API stubs present; UI pending)
- Moderate community posts (delete inappropriate content)

## System
- API logs, error logs, user activity logs (stub tables present)
- Database backups: schedule regular dumps of PostgreSQL
- Security monitoring: review rate-limit events and failed logins
