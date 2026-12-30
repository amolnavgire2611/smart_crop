# Testing Documentation

## Backend tests
Location: `backend/tests/test_api.py`
Framework: pytest + fastapi.testclient

Run:
```bash
cd backend
source venv/bin/activate
pip install pytest httpx
python -m pytest tests/ -v
```

Covered: register/login/refresh, refresh-vs-access separation, forgot/reset password (single-use), RBAC (admin 403 for farmer), detection flow (upload → detail → history → report → delete), crops/diseases CRUD, weather/assistant/community, notifications/experts/consultations.

## Missing (to add)
- Frontend component/validation/responsive tests
- AI accuracy: precision/recall/F1/confusion matrix, unseen-image testing, confidence calibration
- End-to-end tests (registration → detection → report)
- File upload edge cases, authorization boundary tests
