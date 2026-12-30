# Changelog

All notable changes to the Smart Crop Disease Detection & Smart Farming Platform will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]
### Added
- Initial public release of the Smart Crop platform scaffold
- Backend: FastAPI + SQLAlchemy, bcrypt + JWT access/refresh tokens, role-based access control
- Backend APIs: auth, dashboard, AI detection, crops, diseases, farms, weather, assistant, notifications, experts/consultations, community, admin overview
- Frontend: React + Vite + Tailwind CSS with landing page, dashboard, and all module pages
- AI: deterministic placeholder classifier (`ml/inference/classifier.py`)
- Documentation: full `docs/` suite, README, feature checklist, installation/API/DB/user/admin/security/testing/deployment guides
- Docker Compose for local development (PostgreSQL + Redis + backend + frontend)

### Changed
- None

### Deprecated
- None

### Removed
- None

### Fixed
- None

### Security
- None

## [1.0.0] - 2026-12-30
### Added
- Initial commit: Smart Crop Disease Detection & Smart Farming Platform
- Functional pilot scaffold with real backend persistence and end-to-end workflows (register → login → detect → history → farms → community)

> Note: AI inference is a deterministic placeholder pending a trained TensorFlow/Keras model. See `docs/FEATURES_CHECKLIST.md` for an honest status breakdown.