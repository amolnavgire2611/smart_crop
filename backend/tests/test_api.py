import os
os.environ["TESTING"] = "1"
import sys
import io
from PIL import Image

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from fastapi.testclient import TestClient
from app.main import app, RESET_TOKENS
from app.database.database import SessionLocal, engine, Base
from app.models.models import *
from app.core.security import hash_password

Base.metadata.create_all(bind=engine)

client = TestClient(app)

ADMIN_EMAIL = "admin@test.com"
ADMIN_PASS = "password123"


def fresh_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        u = User(email=ADMIN_EMAIL, hashed_password=hash_password(ADMIN_PASS), full_name="Admin User", role="admin")
        db.add(u); db.commit(); db.refresh(u)
        db.add(UserProfile(user_id=u.id)); db.commit()
    finally:
        db.close()


def test_register_and_login_refresh():
    fresh_db()
    r = client.post("/api/auth/register", json={"email": "farmer@test.com", "password": "password123", "full_name": "Farmer One", "role": "farmer"})
    assert r.status_code == 200, r.text
    body = r.json(); assert body["email"] == "farmer@test.com"

    r = client.post("/api/auth/login", json={"email": "farmer@test.com", "password": "password123"})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["access_token"]
    assert body["refresh_token"]
    assert body["user"]["role"] == "farmer"

    # refresh token works to get new access
    r = client.post("/api/auth/refresh", json={"refresh_token": body["refresh_token"]})
    assert r.status_code == 200, r.text
    assert r.json()["access_token"]

    # refresh token must NOT work as access token
    r = client.get("/api/dashboard", headers={"Authorization": f"Bearer {body['refresh_token']}"})
    assert r.status_code == 401

    # wrong password fails
    r = client.post("/api/auth/login", json={"email": "farmer@test.com", "password": "wrong"})
    assert r.status_code == 401


def test_forgot_and_reset_password():
    fresh_db()
    client.post("/api/auth/register", json={"email": "pw@test.com", "password": "oldpass", "full_name": "Pw User"})
    r = client.post("/api/auth/forgot-password", json={"email": "pw@test.com", "password": "unused"})
    assert r.status_code == 200
    assert RESET_TOKENS
    token = list(RESET_TOKENS.keys())[0]
    r = client.post("/api/auth/reset-password", json={"token": token, "new_password": "newpass123"})
    assert r.status_code == 200, r.text
    # token single-use
    r = client.post("/api/auth/reset-password", json={"token": token, "new_password": "newpass123"})
    assert r.status_code == 400
    # login with new password works
    r = client.post("/api/auth/login", json={"email": "pw@test.com", "password": "newpass123"})
    assert r.status_code == 200
    # old password no longer works
    r = client.post("/api/auth/login", json={"email": "pw@test.com", "password": "oldpass"})
    assert r.status_code == 401


def test_role_based_admin_access():
    fresh_db()
    # admin logs in
    r = client.post("/api/auth/login", json={"email": ADMIN_EMAIL, "password": ADMIN_PASS})
    assert r.status_code == 200
    admin_token = r.json()["access_token"]
    r = client.get("/api/admin/overview", headers={"Authorization": f"Bearer {admin_token}"})
    assert r.status_code == 200, r.text

    # register a farmer
    client.post("/api/auth/register", json={"email": "f@test.com", "password": "pw", "full_name": "F"})
    r = client.post("/api/auth/login", json={"email": "f@test.com", "password": "pw"})
    farmer_token = r.json()["access_token"]
    # farmer cannot access admin overview
    r = client.get("/api/admin/overview", headers={"Authorization": f"Bearer {farmer_token}"})
    assert r.status_code == 403


def test_detection_flow():
    fresh_db()
    client.post("/api/auth/register", json={"email": "farmer@test.com", "password": "password123", "full_name": "F"})
    r = client.post("/api/auth/login", json={"email": "farmer@test.com", "password": "password123"})
    token = r.json()["access_token"]

    img = Image.new("RGB", (100, 100), color=(120, 160, 60))
    buf = io.BytesIO(); img.save(buf, format="JPEG"); buf.seek(0)

    r = client.post("/api/detection/predict", headers={"Authorization": f"Bearer {token}"},
                    files={"file": ("leaf.jpg", buf, "image/jpeg")}, data={"crop_hint": "Tomato"})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["crop_name"] == "Tomato"
    assert body["status"] in ("healthy", "infected")
    assert 0 <= body["confidence"] <= 1
    assert body["model_version"]
    assert body["image_url"]

    det_id = body["id"]
    r = client.get(f"/api/detection/{det_id}", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    r = client.get("/api/detection/history", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200 and len(r.json()) == 1
    r = client.get(f"/api/detection/{det_id}/report", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200 and "report" in r.json()
    r = client.delete(f"/api/detection/{det_id}", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    r = client.get("/api/detection/history", headers={"Authorization": f"Bearer {token}"})
    assert len(r.json()) == 0


def test_crops_and_diseases_crud():
    fresh_db()
    admin_token = client.post("/api/auth/login", json={"email": ADMIN_EMAIL, "password": ADMIN_PASS}).json()["access_token"]
    r = client.get("/api/crops")
    assert r.status_code == 200
    r = client.post("/api/crops", json={"name": "TestCrop", "description": "desc"}, headers={"Authorization": f"Bearer {admin_token}"})
    assert r.status_code == 200
    cid = r.json()["id"]
    r = client.get(f"/api/crops/{cid}")
    assert r.json()["name"] == "TestCrop"
    r = client.put(f"/api/crops/{cid}", json={"name": "TestCrop2"}, headers={"Authorization": f"Bearer {admin_token}"})
    assert r.status_code == 200
    r = client.delete(f"/api/crops/{cid}", headers={"Authorization": f"Bearer {admin_token}"})
    assert r.status_code == 200


def test_weather_and_assistant_and_community():
    fresh_db()
    client.post("/api/auth/register", json={"email": "u@test.com", "password": "pw"})
    token = client.post("/api/auth/login", json={"email": "u@test.com", "password": "pw"}).json()["access_token"]
    r = client.get("/api/weather/current?location=Delhi")
    assert r.status_code == 200 and "temp" in r.json()
    r = client.get("/api/weather/forecast?location=Delhi")
    assert r.status_code == 200 and len(r.json()["days"]) == 7
    r = client.post("/api/assistant/chat", headers={"Authorization": f"Bearer {token}"}, json={"message": "tomato care tips"})
    assert r.status_code == 200 and r.json()["reply"]
    r = client.post("/api/community/posts", headers={"Authorization": f"Bearer {token}"}, json={"content": "hello community"})
    assert r.status_code == 200
    r = client.get("/api/community/posts")
    assert len(r.json()) >= 1


def test_notifications_and_experts_and_consult():
    fresh_db()
    client.post("/api/auth/register", json={"email": "u@test.com", "password": "pw"})
    token = client.post("/api/auth/login", json={"email": "u@test.com", "password": "pw"}).json()["access_token"]
    r = client.get("/api/experts")
    assert r.status_code == 200 and len(r.json()) >= 1
    r = client.post("/api/consultations", headers={"Authorization": f"Bearer {token}"}, json={"expert_id": 1, "question": "q?"})
    assert r.status_code == 200
    r = client.get("/api/consultations", headers={"Authorization": f"Bearer {token}"})
    assert len(r.json()) == 1
    r = client.get("/api/notifications", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
