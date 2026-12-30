from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from fastapi.exceptions import RequestValidationError
from sqlalchemy.orm import Session
from app.database.database import Base, engine, get_db
from app.models.models import *
from app.core.security import *
from pydantic import BaseModel, Field
from typing import Literal, Optional, List
from io import BytesIO
from PIL import Image, UnidentifiedImageError
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import urlopen
import json
import os
import secrets
import sys
import time
import uuid

# Make the workspace's ml package importable when Uvicorn runs from backend/.
_PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from ml.inference.classifier import predict_image  # noqa: E402

# Simple in-memory store for single-use reset tokens (demo scope).
RESET_TOKENS: dict[str, str] = {}

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Smart Crop Disease Platform API")

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter


def rate_limit(n: str):
    """No-op rate limit during tests so all tests share one TestClient IP."""
    if os.getenv("TESTING"):
        return lambda f: f
    return limiter.limit(f"{n}/minute")


@app.exception_handler(RateLimitExceeded)
async def rate_limit_handler(request: Request, exc: RateLimitExceeded):
    from fastapi.responses import JSONResponse
    return JSONResponse(status_code=429, content={"detail": "Rate limit exceeded. Please try again later."})


@app.exception_handler(RequestValidationError)
async def validation_handler(request: Request, exc: RequestValidationError):
    from fastapi.responses import JSONResponse
    return JSONResponse(status_code=422, content={"detail": "Validation error", "errors": exc.errors()})


app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")

# ---------- Schemas ----------
class RegisterIn(BaseModel):
    email: str
    password: str
    full_name: Optional[str] = None

class LoginIn(BaseModel):
    email: str
    password: str

class FarmIn(BaseModel):
    name: str
    location: Optional[str] = None
    area: Optional[float] = None
    soil_type: Optional[str] = None
    crop: Optional[str] = None
    sowing_date: Optional[str] = None
    harvest_date: Optional[str] = None
    irrigation_type: Optional[str] = None
    growth_stage: Optional[str] = None

class CropIn(BaseModel):
    name: str
    description: Optional[str] = None

class CropRecommendationIn(BaseModel):
    soil_type: Literal["clay", "loamy", "sandy", "black"]
    average_temperature_c: float = Field(ge=-5, le=50)
    seasonal_rainfall_mm: float = Field(ge=0, le=5000)
    season: Literal["Kharif", "Rabi", "Summer"]

class DiseaseScreenIn(BaseModel):
    crop_name: Literal["Tomato", "Potato", "Corn"]
    symptoms: List[str] = Field(min_length=1, max_length=7)

class DiseaseIn(BaseModel):
    name: str
    symptoms: Optional[str] = None
    treatment: Optional[str] = None

class ConsultIn(BaseModel):
    expert_id: Optional[int] = None
    question: str

class PostIn(BaseModel):
    content: str

class AssistantIn(BaseModel):
    message: str = Field(min_length=2, max_length=2000)

# ---------- Auth ----------
@app.post("/api/auth/register")
def register(data: RegisterIn, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == data.email).first():
        raise HTTPException(400, "Email already registered")
    u = User(email=data.email, hashed_password=hash_password(data.password), full_name=data.full_name, role="farmer")
    db.add(u); db.commit(); db.refresh(u)
    db.add(UserProfile(user_id=u.id)); db.commit()
    return {"id": u.id, "email": u.email}

@app.post("/api/auth/login")
@rate_limit("5/minute")
def login(request: Request, data: LoginIn, db: Session = Depends(get_db)):
    u = db.query(User).filter(User.email == data.email).first()
    if not u or not verify_password(data.password, u.hashed_password):
        raise HTTPException(401, "Invalid credentials")
    token = create_access_token({"sub": u.email, "role": u.role, "id": u.id})
    refresh = create_refresh_token({"sub": u.email, "id": u.id})
    return {"access_token": token, "refresh_token": refresh, "token_type": "bearer", "user": {"id": u.id, "email": u.email, "role": u.role, "full_name": u.full_name}}

@app.post("/api/auth/refresh")
def refresh_token(data: dict, db: Session = Depends(get_db)):
    token = data.get("refresh_token")
    if not token:
        raise HTTPException(400, "Missing refresh token")
    try:
        payload = decode_token(token, expected_type="refresh")
    except Exception:
        raise HTTPException(401, "Invalid or expired refresh token")
    u = db.query(User).filter(User.email == payload.get("sub")).first()
    if not u:
        raise HTTPException(401, "User not found")
    return {"access_token": create_access_token({"sub": u.email, "role": u.role, "id": u.id}), "token_type": "bearer"}

@app.post("/api/auth/forgot-password")
@rate_limit("3/minute")
def forgot_password(request: Request, data: LoginIn, db: Session = Depends(get_db)):
    u = db.query(User).filter(User.email == data.email).first()
    if u:
        reset = secrets.token_urlsafe(32)
        RESET_TOKENS[reset] = u.email
        # In production: email reset link. Placeholder: log to console.
        print(f"[DEV] password reset link for {u.email}: /reset-password?token={reset}")
    return {"message": "If the email exists, a reset link was sent."}

@app.post("/api/auth/reset-password")
def reset_password(data: dict, db: Session = Depends(get_db)):
    token = data.get("token")
    new_password = data.get("new_password")
    if not token or not new_password:
        raise HTTPException(400, "Missing token or new_password")
    email = RESET_TOKENS.pop(token, None)
    if not email:
        raise HTTPException(400, "Invalid or expired reset token")
    u = db.query(User).filter(User.email == email).first()
    if not u:
        raise HTTPException(404, "User not found")
    u.hashed_password = hash_password(new_password)
    db.commit()
    return {"message": "Password updated successfully"}

from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
bearer = HTTPBearer(auto_error=False)
def get_current_user(creds: HTTPAuthorizationCredentials = Depends(bearer), db: Session = Depends(get_db)):
    if not creds: raise HTTPException(401, "Not authenticated")
    try:
        payload = decode_token(creds.credentials, expected_type="access")
    except Exception:
        raise HTTPException(401, "Invalid token")
    u = db.query(User).filter(User.email == payload["sub"]).first()
    if not u: raise HTTPException(401, "User not found")
    return u

# ---------- Dashboard ----------
@app.get("/api/dashboard")
def dashboard(user=Depends(get_current_user), db: Session = Depends(get_db)):
    total = db.query(Detection).filter(Detection.user_id == user.id).count()
    healthy = db.query(Detection).filter(Detection.user_id == user.id, Detection.status == "healthy").count()
    infected = total - healthy
    recent = db.query(Detection).filter(Detection.user_id == user.id).order_by(Detection.created_at.desc()).limit(5).all()
    return {
        "total_scans": total,
        "healthy": healthy,
        "infected": infected,
        "disease_percentage": round((infected/total*100) if total else 0, 2),
        "recent": [{"id": d.id, "crop": d.crop_name, "disease": d.disease_name, "status": d.status, "confidence": d.confidence, "created_at": d.created_at.isoformat()} for d in recent]
    }

@app.get("/api/dashboard/statistics")
def stats(user=Depends(get_current_user), db: Session = Depends(get_db)):
    return {"monthly": []}

@app.get("/api/dashboard/recent-activity")
def recent_activity(user=Depends(get_current_user), db: Session = Depends(get_db)):
    return []

# ---------- Detection ----------
@app.post("/api/detection/predict")
def predict(file: UploadFile = File(...), user=Depends(get_current_user), db: Session = Depends(get_db)):
    allowed_formats = {"jpeg", "jpg", "png", "webp"}
    extension = os.path.splitext(file.filename or "")[1].lower().lstrip(".")
    if extension not in allowed_formats:
        raise HTTPException(400, "Unsupported file type")
    image_data = file.file.read(10 * 1024 * 1024 + 1)
    if len(image_data) > 10 * 1024 * 1024:
        raise HTTPException(413, "Image must be 10 MB or smaller")
    try:
        with Image.open(BytesIO(image_data)) as image:
            if image.format.lower() not in allowed_formats:
                raise HTTPException(400, "File contents are not a supported image")
            if image.width * image.height > 20_000_000:
                raise HTTPException(400, "Image dimensions are too large")
            image.verify()
    except (UnidentifiedImageError, OSError, SyntaxError, Image.DecompressionBombError):
        raise HTTPException(400, "File contents are not a valid image")

    # Re-open the image for inference (verify() consumed the file handle)
    with Image.open(BytesIO(image_data)) as image:
        image.load()
        prediction = predict_image(image)

    # Save the uploaded image to disk
    save_name = f"{user.id}_{uuid.uuid4().hex}.{extension}"
    save_path = os.path.join(UPLOAD_DIR, save_name)
    with open(save_path, "wb") as f:
        f.write(image_data)

    # Persist detection to the database
    detection = Detection(
        user_id=user.id,
        crop_name=prediction["crop_name"],
        disease_name=prediction["disease_name"],
        status=prediction["status"],
        confidence=prediction["confidence"],
        image_path=save_name,
        model_version=prediction["model_version"],
    )
    db.add(detection)
    db.commit()
    db.refresh(detection)

    return {
        "id": detection.id,
        "crop_name": prediction["crop_name"],
        "disease_name": prediction["disease_name"],
        "status": prediction["status"],
        "confidence": prediction["confidence"],
        "model_version": prediction["model_version"],
        "description": prediction["description"],
        "symptoms": prediction["symptoms"],
        "prevention": prediction["prevention"],
        "treatment": prediction["treatment"],
        "candidates": prediction["candidates"],
        "image_url": f"/uploads/{save_name}",
        "raw_features": prediction["raw_features"],
        "created_at": detection.created_at.isoformat(),
    }

@app.post("/api/detection/screen")
def screen_disease(data: DiseaseScreenIn, user=Depends(get_current_user)):
    symptom_labels = {
        "concentric_spots": "Brown spots with concentric rings",
        "yellow_lower_leaves": "Yellowing that starts on lower leaves",
        "water_soaked_spots": "Dark, water-soaked leaf patches",
        "white_growth": "White growth on the underside of leaves",
        "rapid_spread": "Symptoms spreading quickly in cool, wet weather",
        "orange_pustules": "Raised orange or brown powdery pustules",
        "long_gray_lesions": "Long gray or tan lesions on leaves",
    }
    if any(symptom not in symptom_labels for symptom in data.symptoms):
        raise HTTPException(422, "One or more selected symptoms are not supported")

    disease_signs = {
        "Tomato": [
            ("Early blight", {"concentric_spots", "yellow_lower_leaves"}),
            ("Late blight", {"water_soaked_spots", "white_growth", "rapid_spread"}),
        ],
        "Potato": [
            ("Early blight", {"concentric_spots", "yellow_lower_leaves"}),
            ("Late blight", {"water_soaked_spots", "white_growth", "rapid_spread"}),
        ],
        "Corn": [
            ("Common rust", {"orange_pustules"}),
            ("Northern leaf blight", {"long_gray_lesions"}),
        ],
    }
    selected = set(data.symptoms)
    candidates = []
    for disease_name, signs in disease_signs[data.crop_name]:
        matches = signs & selected
        if matches:
            candidates.append({
                "name": disease_name,
                "matching_signs": [symptom_labels[symptom] for symptom in sorted(matches)],
            })

    return {
        "crop_name": data.crop_name,
        "candidates": sorted(candidates, key=lambda candidate: -len(candidate["matching_signs"])),
        "notice": "This is a symptom-matching screen, not an image diagnosis or confirmed disease. "
                  "Similar symptoms can have different causes; consult a local crop specialist.",
    }

@app.get("/api/detection/history")
def history(user=Depends(get_current_user), db: Session = Depends(get_db)):
    ds = db.query(Detection).filter(Detection.user_id == user.id).order_by(Detection.created_at.desc()).all()
    return [{"id": d.id, "crop": d.crop_name, "disease": d.disease_name, "status": d.status, "confidence": d.confidence, "created_at": d.created_at.isoformat(), "image_url": f"/uploads/{d.image_path}"} for d in ds]

@app.get("/api/detection/{did}")
def get_detection(did: int, user=Depends(get_current_user), db: Session = Depends(get_db)):
    d = db.query(Detection).filter(Detection.id == did, Detection.user_id == user.id).first()
    if not d: raise HTTPException(404, "Not found")
    return {"id": d.id, "crop": d.crop_name, "disease": d.disease_name, "status": d.status, "confidence": d.confidence, "created_at": d.created_at.isoformat()}

@app.delete("/api/detection/{did}")
def del_detection(did: int, user=Depends(get_current_user), db: Session = Depends(get_db)):
    d = db.query(Detection).filter(Detection.id == did, Detection.user_id == user.id).first()
    if not d: raise HTTPException(404, "Not found")
    image_path = os.path.abspath(os.path.join(UPLOAD_DIR, d.image_path)) if d.image_path else None
    upload_root = os.path.abspath(UPLOAD_DIR)
    if image_path and os.path.dirname(image_path) != upload_root:
        raise HTTPException(500, "Stored image path is invalid")
    db.delete(d); db.commit()
    if image_path:
        try:
            os.remove(image_path)
        except FileNotFoundError:
            pass
    return {"ok": True}

@app.get("/api/detection/{did}/report")
def report(did: int, user=Depends(get_current_user), db: Session = Depends(get_db)):
    d = db.query(Detection).filter(Detection.id == did, Detection.user_id == user.id).first()
    if not d: raise HTTPException(404, "Not found")
    return {"report": f"Crop: {d.crop_name}\nDisease: {d.disease_name}\nStatus: {d.status}\nConfidence: {d.confidence}"}

# ---------- Crops ----------
@app.post("/api/crops/recommend")
def recommend_crops(data: CropRecommendationIn, user=Depends(get_current_user)):
    profiles = [
        {"name": "Rice", "soils": {"clay", "loamy"}, "temperature": (22, 32), "rainfall": (1000, 2500), "seasons": {"Kharif"}},
        {"name": "Wheat", "soils": {"loamy", "clay"}, "temperature": (10, 25), "rainfall": (300, 900), "seasons": {"Rabi"}},
        {"name": "Maize", "soils": {"loamy", "sandy"}, "temperature": (18, 32), "rainfall": (500, 1200), "seasons": {"Kharif", "Summer"}},
        {"name": "Pearl millet", "soils": {"sandy", "loamy", "black"}, "temperature": (25, 35), "rainfall": (200, 700), "seasons": {"Kharif"}},
        {"name": "Potato", "soils": {"loamy", "sandy"}, "temperature": (15, 25), "rainfall": (500, 1000), "seasons": {"Rabi"}},
        {"name": "Cotton", "soils": {"black", "loamy"}, "temperature": (21, 35), "rainfall": (500, 1000), "seasons": {"Kharif"}},
    ]

    recommendations = []
    for crop in profiles:
        low_temp, high_temp = crop["temperature"]
        low_rain, high_rain = crop["rainfall"]
        temperature_gap = max(low_temp - data.average_temperature_c, 0, data.average_temperature_c - high_temp)
        rainfall_gap = max(low_rain - data.seasonal_rainfall_mm, 0, data.seasonal_rainfall_mm - high_rain)
        soil_score = 100 if data.soil_type in crop["soils"] else 40
        temperature_score = max(0, 100 - temperature_gap * 10)
        rainfall_score = max(0, 100 - rainfall_gap * 0.1)
        season_score = 100 if data.season in crop["seasons"] else 55
        score = round(soil_score * 0.35 + temperature_score * 0.3 + rainfall_score * 0.25 + season_score * 0.1)
        reasons = []
        if soil_score == 100:
            reasons.append(f"{data.soil_type.title()} soil is a common fit")
        if temperature_score == 100:
            reasons.append("Temperature is within the preferred range")
        if rainfall_score == 100:
            reasons.append("Rainfall is within the typical seasonal range")
        if season_score == 100:
            reasons.append(f"{data.season} is a commonly suitable season")
        recommendations.append({
            "name": crop["name"],
            "match_score": score,
            "reasons": reasons,
            "typical_temperature_c": list(crop["temperature"]),
            "typical_seasonal_rainfall_mm": list(crop["rainfall"]),
            "seasons": sorted(crop["seasons"]),
        })

    recommendations.sort(key=lambda result: (-result["match_score"], result["name"]))
    return {
        "recommendations": recommendations[:3],
        "notice": "Rule-based guidance using the provided soil, temperature, rainfall, and season. "
                  "Check local varieties, water access, and agricultural advice before planting.",
    }

@app.get("/api/crops")
def list_crops(db: Session = Depends(get_db)):
    guides = [
        {"name": "Tomato", "description": "Warm-season vegetable that needs sun, support, and steady moisture.", "growing_conditions": "Best growth is generally around 18–30°C; protect from frost and prolonged heat.", "soil_requirements": "Well-drained loam rich in organic matter; avoid waterlogged soil.", "irrigation": "Water the root zone consistently and avoid frequent leaf wetting.", "common_diseases": "Early blight, late blight, bacterial spot, and viruses.", "pests": "Whiteflies, aphids, fruit borers, and spider mites.", "prevention": "Rotate crops, space plants for airflow, remove diseased debris, and use clean transplants.", "harvesting": "Harvest when fruit reaches the desired mature color and firmness."},
        {"name": "Potato", "description": "Cool-season tuber crop grown in loose, well-drained soil.", "growing_conditions": "Moderate temperatures are preferred; heat can reduce tuber formation.", "soil_requirements": "Loose, well-drained sandy loam or loam; avoid compacted or waterlogged ground.", "irrigation": "Keep soil evenly moist during tuber formation without saturating it.", "common_diseases": "Late blight, early blight, and bacterial wilt.", "pests": "Aphids, cutworms, and potato tuber moth.", "prevention": "Use healthy seed tubers, rotate crops, earth up plants, and remove infected debris.", "harvesting": "Harvest after skins have set and vines have naturally matured or been managed locally."},
        {"name": "Rice", "description": "Warm-season cereal commonly grown in flooded or carefully managed wet systems.", "growing_conditions": "Warm conditions and reliable water are important; methods vary by region.", "soil_requirements": "Clay or loam soils that retain water are commonly used.", "irrigation": "Water demand is high in flooded systems; alternate wetting methods require local guidance.", "common_diseases": "Blast, bacterial leaf blight, and sheath blight.", "pests": "Stem borers, planthoppers, and leaf folders.", "prevention": "Use locally recommended varieties, balanced nutrients, and field sanitation.", "harvesting": "Harvest when most grains are mature and the crop has reached local harvest indicators."},
        {"name": "Wheat", "description": "Cool-season cereal grown for grain in temperate and subtropical regions.", "growing_conditions": "Cool vegetative growth followed by dry, mild conditions during grain filling is generally favorable.", "soil_requirements": "Well-drained loam or clay loam with adequate fertility.", "irrigation": "Schedule irrigation by growth stage, soil moisture, and local water guidance.", "common_diseases": "Rusts, powdery mildew, and Fusarium head blight.", "pests": "Aphids, termites, and armyworms.", "prevention": "Use resistant local varieties, rotate crops, and avoid excess nitrogen.", "harvesting": "Harvest when heads and grain reach local maturity and moisture targets."},
        {"name": "Corn", "description": "Warm-season cereal that performs best with sunlight and adequate moisture.", "growing_conditions": "Warm weather during establishment and flowering; avoid moisture stress around pollination.", "soil_requirements": "Fertile, well-drained loam or sandy loam.", "irrigation": "Prioritize moisture around tasseling, silking, and grain fill where irrigation is available.", "common_diseases": "Common rust, northern leaf blight, and stalk rots.", "pests": "Fall armyworm, stem borers, and cutworms.", "prevention": "Scout early, rotate crops, manage crop residue, and choose locally adapted hybrids.", "harvesting": "Harvest grain or fresh ears at the maturity stage appropriate to the intended use."},
        {"name": "Apple", "description": "Temperate fruit tree whose variety and chill requirements must suit the local climate.", "growing_conditions": "Requires a locally suitable winter chill period and a frost-aware flowering site.", "soil_requirements": "Deep, well-drained loam; avoid sites with standing water.", "irrigation": "Provide consistent root-zone moisture, especially during fruit development.", "common_diseases": "Apple scab, powdery mildew, and fire blight.", "pests": "Codling moth, aphids, and mites.", "prevention": "Prune for airflow, remove fallen infected leaves, and monitor pests using local guidance.", "harvesting": "Harvest by variety-specific maturity indicators; fruit color alone may be insufficient."},
        {"name": "Grape", "description": "Perennial vine crop that needs sunlight, airflow, and a suitable local variety.", "growing_conditions": "Warm sunny growing season with conditions suited to the chosen variety.", "soil_requirements": "Well-drained soil; avoid persistent waterlogging.", "irrigation": "Manage water by growth stage and local production goals; avoid prolonged leaf wetness.", "common_diseases": "Powdery mildew, downy mildew, and bunch rots.", "pests": "Mealybugs, leafhoppers, and fruit moths.", "prevention": "Train and prune vines for airflow, remove infected material, and scout regularly.", "harvesting": "Harvest when variety-specific sweetness, acidity, and intended-use targets are met."},
        {"name": "Pearl millet", "description": "Heat- and drought-tolerant cereal suited to many semi-arid farming systems.", "growing_conditions": "Warm conditions and a relatively short growing season are commonly suitable.", "soil_requirements": "Adapted to sandy and loamy soils, including some low-fertility settings.", "irrigation": "Often rain-fed; establish the crop well and avoid waterlogging.", "common_diseases": "Downy mildew, rust, and ergot.", "pests": "Shoot fly, stem borers, and head miner.", "prevention": "Use locally resistant seed, rotate crops, and remove volunteer plants where advised.", "harvesting": "Harvest when panicles and grain mature and dry sufficiently for safe storage."},
        {"name": "Cotton", "description": "Warm-season fiber crop with a long frost-free growing period.", "growing_conditions": "Warm temperatures and a long season; rainfall and irrigation needs depend strongly on region.", "soil_requirements": "Deep, well-drained loam; black soils are used in many cotton-growing regions.", "irrigation": "Avoid water stress during flowering and boll development while preventing waterlogging.", "common_diseases": "Fusarium wilt, bacterial blight, and boll rots.", "pests": "Bollworms, whiteflies, aphids, and jassids.", "prevention": "Use locally approved varieties, scout regularly, rotate crops, and follow integrated pest management.", "harvesting": "Pick when bolls open and fiber is dry; follow local harvest and storage practices."},
    ]
    fields = ("description", "growing_conditions", "soil_requirements", "irrigation", "common_diseases", "pests", "prevention", "harvesting")
    changed = False
    for guide in guides:
        crop = db.query(Crop).filter(Crop.name == guide["name"]).first()
        if crop is None:
            db.add(Crop(**guide))
            changed = True
            continue
        if not crop.description or crop.description == f"{crop.name} crop info":
            crop.description = guide["description"]
            changed = True
        for field in fields[1:]:
            if not getattr(crop, field):
                setattr(crop, field, guide[field])
                changed = True
    if changed:
        db.commit()
    cs = db.query(Crop).order_by(Crop.name).all()
    return [{
        "id": c.id,
        "name": c.name,
        "description": c.description,
        "growing_conditions": c.growing_conditions,
        "soil_requirements": c.soil_requirements,
        "irrigation": c.irrigation,
        "common_diseases": c.common_diseases,
        "pests": c.pests,
        "prevention": c.prevention,
        "harvesting": c.harvesting,
    } for c in cs]

@app.get("/api/crops/{cid}")
def get_crop(cid: int, db: Session = Depends(get_db)):
    c = db.query(Crop).filter(Crop.id == cid).first()
    if not c: raise HTTPException(404, "Not found")
    return {"id": c.id, "name": c.name, "description": c.description}

@app.post("/api/crops")
def add_crop(data: CropIn, user=Depends(get_current_user), db: Session = Depends(get_db)):
    c = Crop(name=data.name, description=data.description)
    db.add(c); db.commit(); db.refresh(c)
    return {"id": c.id, "name": c.name}

@app.put("/api/crops/{cid}")
def upd_crop(cid: int, data: CropIn, user=Depends(get_current_user), db: Session = Depends(get_db)):
    c = db.query(Crop).filter(Crop.id == cid).first()
    if not c: raise HTTPException(404, "Not found")
    c.name = data.name; c.description = data.description; db.commit()
    return {"ok": True}

@app.delete("/api/crops/{cid}")
def del_crop(cid: int, user=Depends(get_current_user), db: Session = Depends(get_db)):
    c = db.query(Crop).filter(Crop.id == cid).first()
    if not c: raise HTTPException(404, "Not found")
    db.delete(c); db.commit()
    return {"ok": True}

# ---------- Diseases ----------
@app.get("/api/diseases")
def list_diseases(db: Session = Depends(get_db)):
    guides = [
        {"name": "Early Blight", "scientific_name": "Alternaria solani", "affected_crops": "Tomato, potato", "symptoms": "Older leaves may develop brown spots with concentric rings; yellowing can spread around lesions.", "causes": "Fungal infection favored by warm, humid conditions and stressed plants.", "spread": "Spores can move in wind, splashing water, and infected crop debris.", "prevention": "Rotate crops, improve airflow, avoid overhead watering, and remove infected debris.", "treatment": "Confirm the cause locally. Use only locally registered products and follow their labels."},
        {"name": "Late Blight", "scientific_name": "Phytophthora infestans", "affected_crops": "Potato, tomato", "symptoms": "Dark, water-soaked lesions can enlarge rapidly; pale growth may appear under humid conditions.", "causes": "A fast-spreading oomycete favored by cool, wet weather.", "spread": "Wind and water can spread spores between plants and fields.", "prevention": "Use healthy planting material, scout during wet weather, and remove infected plants safely.", "treatment": "Seek prompt local confirmation. Follow local disease alerts and registered product labels."},
        {"name": "Common Rust", "scientific_name": "Puccinia sorghi", "affected_crops": "Corn (maize)", "symptoms": "Raised orange-brown powdery pustules may appear on both leaf surfaces.", "causes": "Fungal rust infection; severity depends on weather and crop susceptibility.", "spread": "Spores disperse through air currents.", "prevention": "Choose locally resistant hybrids, scout fields, and manage volunteer corn where advised.", "treatment": "Confirm rust and severity with a local specialist before treatment; follow registered labels."},
        {"name": "Northern Leaf Blight", "scientific_name": "Exserohilum turcicum", "affected_crops": "Corn (maize)", "symptoms": "Long, gray-green to tan cigar-shaped lesions develop on leaves.", "causes": "Fungal infection often favored by extended leaf wetness and susceptible varieties.", "spread": "Spores move from infected residue and plants, particularly in wet weather.", "prevention": "Rotate crops, manage infected residue, and use locally resistant hybrids.", "treatment": "Confirm symptoms locally and follow regional recommendations and product labels."},
    ]
    fields = ("scientific_name", "affected_crops", "symptoms", "causes", "spread", "prevention", "treatment")
    changed = False
    for guide in guides:
        disease = db.query(Disease).filter(Disease.name == guide["name"]).first()
        if disease is None:
            db.add(Disease(**guide))
            changed = True
            continue
        for field in fields:
            current_value = getattr(disease, field)
            if not current_value or (field == "symptoms" and current_value == "spots") or (field == "treatment" and current_value == "expert consultation"):
                setattr(disease, field, guide[field])
                changed = True
    if changed:
        db.commit()
    ds = db.query(Disease).order_by(Disease.name).all()
    return [{
        "id": d.id,
        "name": d.name,
        "scientific_name": d.scientific_name,
        "affected_crops": d.affected_crops,
        "symptoms": d.symptoms,
        "causes": d.causes,
        "spread": d.spread,
        "prevention": d.prevention,
        "treatment": d.treatment,
    } for d in ds]

@app.get("/api/diseases/{did}")
def get_disease(did: int, db: Session = Depends(get_db)):
    d = db.query(Disease).filter(Disease.id == did).first()
    if not d: raise HTTPException(404, "Not found")
    return {"id": d.id, "name": d.name, "symptoms": d.symptoms, "treatment": d.treatment}

@app.post("/api/diseases")
def add_disease(data: DiseaseIn, user=Depends(get_current_user), db: Session = Depends(get_db)):
    d = Disease(name=data.name, symptoms=data.symptoms, treatment=data.treatment)
    db.add(d); db.commit(); db.refresh(d)
    return {"id": d.id, "name": d.name}

@app.put("/api/diseases/{did}")
def upd_disease(did: int, data: DiseaseIn, user=Depends(get_current_user), db: Session = Depends(get_db)):
    d = db.query(Disease).filter(Disease.id == did).first()
    if not d: raise HTTPException(404, "Not found")
    d.name = data.name; d.symptoms = data.symptoms; d.treatment = data.treatment; db.commit()
    return {"ok": True}

@app.delete("/api/diseases/{did}")
def del_disease(did: int, user=Depends(get_current_user), db: Session = Depends(get_db)):
    d = db.query(Disease).filter(Disease.id == did).first()
    if not d: raise HTTPException(404, "Not found")
    db.delete(d); db.commit()
    return {"ok": True}

# ---------- Farms ----------
@app.get("/api/farms")
def list_farms(user=Depends(get_current_user), db: Session = Depends(get_db)):
    fs = db.query(Farm).filter(Farm.user_id == user.id).all()
    return [{"id": f.id, "name": f.name, "location": f.location, "area": f.area, "crop": f.crop, "growth_stage": f.growth_stage} for f in fs]

@app.post("/api/farms")
def add_farm(data: FarmIn, user=Depends(get_current_user), db: Session = Depends(get_db)):
    f = Farm(user_id=user.id, **data.dict())
    db.add(f); db.commit(); db.refresh(f)
    return {"id": f.id, "name": f.name}

@app.put("/api/farms/{fid}")
def upd_farm(fid: int, data: FarmIn, user=Depends(get_current_user), db: Session = Depends(get_db)):
    f = db.query(Farm).filter(Farm.id == fid, Farm.user_id == user.id).first()
    if not f: raise HTTPException(404, "Not found")
    for k, v in data.dict().items(): setattr(f, k, v)
    db.commit()
    return {"ok": True}

@app.delete("/api/farms/{fid}")
def del_farm(fid: int, user=Depends(get_current_user), db: Session = Depends(get_db)):
    f = db.query(Farm).filter(Farm.id == fid, Farm.user_id == user.id).first()
    if not f: raise HTTPException(404, "Not found")
    db.delete(f); db.commit()
    return {"ok": True}

# ---------- Weather ----------
WEATHER_CACHE = {}
WEATHER_CACHE_SECONDS = 600

def _read_weather_json(url: str):
    try:
        with urlopen(url, timeout=10) as response:
            return json.load(response)
    except (URLError, TimeoutError, json.JSONDecodeError) as error:
        raise HTTPException(502, "Live weather data is temporarily unavailable.") from error

def _weather_description(code: int) -> str:
    if code == 0:
        return "Clear sky"
    if code in (1, 2):
        return "Mostly clear" if code == 1 else "Partly cloudy"
    if code == 3:
        return "Overcast"
    if code in (45, 48):
        return "Fog"
    if code in (51, 53, 55, 56, 57):
        return "Drizzle"
    if code in (61, 63, 65, 66, 67):
        return "Rain"
    if code in (71, 73, 75, 77, 85, 86):
        return "Snow"
    if code in (80, 81, 82):
        return "Rain showers"
    if code in (95, 96, 99):
        return "Thunderstorm"
    return "Unknown conditions"

def _get_weather(location: str):
    location = location.strip()
    if not location:
        raise HTTPException(422, "Location cannot be empty")
    cache_key = location.casefold()
    cached = WEATHER_CACHE.get(cache_key)
    if cached and time.monotonic() - cached["cached_at"] < WEATHER_CACHE_SECONDS:
        return cached["data"]

    geocode_url = "https://geocoding-api.open-meteo.com/v1/search?" + urlencode({
        "name": location,
        "count": 1,
        "language": "en",
        "format": "json",
    })
    places = _read_weather_json(geocode_url).get("results") or []
    if not places:
        raise HTTPException(404, "No matching location was found")
    place = places[0]
    forecast_url = "https://api.open-meteo.com/v1/forecast?" + urlencode({
        "latitude": place["latitude"],
        "longitude": place["longitude"],
        "current": "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m,weather_code",
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max,weather_code",
        "timezone": "auto",
        "forecast_days": 7,
    })
    forecast_data = _read_weather_json(forecast_url)
    current = forecast_data.get("current", {})
    daily = forecast_data.get("daily", {})
    required_current = ("temperature_2m", "relative_humidity_2m", "precipitation", "wind_speed_10m", "weather_code", "time")
    required_daily = ("time", "temperature_2m_max", "temperature_2m_min", "precipitation_probability_max", "weather_code")
    if any(field not in current for field in required_current) or any(field not in daily for field in required_daily):
        raise HTTPException(502, "Weather provider returned incomplete data")

    location_name = ", ".join(filter(None, (place.get("name"), place.get("admin1"), place.get("country"))))
    days = []
    alerts = []
    for index, day in enumerate(daily["time"]):
        code = int(daily["weather_code"][index])
        precipitation_probability = daily["precipitation_probability_max"][index] or 0
        days.append({
            "date": day,
            "high_c": daily["temperature_2m_max"][index],
            "low_c": daily["temperature_2m_min"][index],
            "rain_probability": precipitation_probability,
            "condition": _weather_description(code),
        })
        if code in (95, 96, 99):
            alerts.append({"type": "warning", "date": day, "message": f"Thunderstorm risk forecast for {day}."})
        elif precipitation_probability >= 70:
            alerts.append({"type": "info", "date": day, "message": f"High chance of precipitation ({precipitation_probability}%) on {day}."})

    result = {
        "location": location_name,
        "current": {
            "temp": current["temperature_2m"],
            "humidity": current["relative_humidity_2m"],
            "rainfall": current["precipitation"],
            "wind": current["wind_speed_10m"],
            "condition": _weather_description(int(current["weather_code"])),
            "observed_at": current["time"],
        },
        "days": days,
        "alerts": alerts,
        "source": "Open-Meteo",
    }
    WEATHER_CACHE[cache_key] = {"cached_at": time.monotonic(), "data": result}
    return result

@app.get("/api/weather/current")
def weather_current(location: str = "Delhi"):
    weather = _get_weather(location)
    return {"location": weather["location"], **weather["current"], "source": weather["source"]}

@app.get("/api/weather/overview")
def weather_overview(location: str = "Delhi"):
    weather = _get_weather(location)
    return {
        "location": weather["location"],
        **weather["current"],
        "days": weather["days"],
        "alerts": weather["alerts"],
        "source": weather["source"],
    }

@app.get("/api/weather/forecast")
def weather_forecast(location: str = "Delhi"):
    weather = _get_weather(location)
    return {"location": weather["location"], "days": weather["days"], "source": weather["source"]}

@app.get("/api/weather/alerts")
def weather_alerts(location: str = "Delhi"):
    return _get_weather(location)["alerts"]

# ---------- Assistant ----------
@app.post("/api/assistant/chat")
def chat(payload: AssistantIn, user=Depends(get_current_user)):
    message = payload.message.strip()
    if not message:
        raise HTTPException(422, "Question cannot be empty")
    question = message.casefold()
    if any(term in question for term in ("early blight", "concentric ring", "concentric spot")):
        reply = (
            "Concentric brown rings and yellowing on older leaves can be consistent with early blight, "
            "but they do not confirm it. Remove badly affected leaves, avoid wetting foliage while watering, "
            "and rotate crops where practical. Use locally approved treatments only as directed."
        )
    elif any(term in question for term in ("late blight", "water-soaked", "water soaked")):
        reply = (
            "Water-soaked dark patches that spread quickly can be a warning sign of late blight. "
            "Avoid moving wet plant material between fields, remove affected material safely, and contact "
            "a local agricultural specialist promptly; visual signs alone cannot confirm the disease."
        )
    elif any(term in question for term in ("rust", "orange pustule", "powdery pustule")):
        reply = (
            "Orange or brown pustules may be consistent with rust on some crops. Check several plants, "
            "record where symptoms appear, and ask a local specialist to confirm before choosing treatment."
        )
    elif any(term in question for term in ("leaf", "spot", "yellow", "wilt", "disease", "symptom")):
        reply = (
            "Leaf symptoms can have disease, pest, nutrient, or water-related causes. Note the crop, "
            "which leaves are affected, how quickly symptoms spread, and recent weather. Use the Disease "
            "Check symptom screen, and seek local confirmation before applying treatment."
        )
    elif any(term in question for term in ("irrigat", "water", "dry", "drought")):
        reply = (
            "Check soil moisture in the root zone before watering, and prefer consistent irrigation over "
            "repeated saturation. Crop stage, soil texture, and local weather change water needs; avoid "
            "watering foliage late in the day when leaf disease is a concern."
        )
    elif any(term in question for term in ("crop", "plant", "sow", "grow", "season")):
        reply = (
            "Use Find a Crop to compare soil type, expected growing-season temperature, rainfall, and "
            "season. The result is a general match, not a yield guarantee; confirm local varieties, water "
            "availability, and planting dates with local agricultural guidance."
        )
    elif any(term in question for term in ("soil", "fertiliz", "nutrient", "fertiliser", "fertilizer")):
        reply = (
            "Base fertilizer decisions on a soil test and crop growth stage rather than appearance alone. "
            "Follow local extension recommendations and product labels; excess fertilizer can harm crops "
            "and water quality."
        )
    else:
        reply = (
            "I can offer general guidance about crop choice, soil, irrigation, and common leaf symptoms. "
            "Include the crop, observed signs, growth stage, and recent weather. For diagnosis or treatment "
            "decisions, consult a local agricultural specialist."
        )
    return {"reply": reply, "source": "local farming guidance", "history_id": None}

@app.get("/api/assistant/history")
def chat_history(user=Depends(get_current_user)):
    return []

# ---------- Notifications ----------
@app.get("/api/notifications")
def list_notifs(user=Depends(get_current_user), db: Session = Depends(get_db)):
    ns = db.query(Notification).filter(Notification.user_id == user.id).order_by(Notification.created_at.desc()).all()
    return [{"id": n.id, "title": n.title, "message": n.message, "type": n.type, "is_read": n.is_read, "created_at": n.created_at.isoformat()} for n in ns]

@app.put("/api/notifications/{nid}/read")
def read_notif(nid: int, user=Depends(get_current_user), db: Session = Depends(get_db)):
    n = db.query(Notification).filter(Notification.id == nid, Notification.user_id == user.id).first()
    if not n: raise HTTPException(404, "Not found")
    n.is_read = True; db.commit()
    return {"ok": True}

# ---------- Experts ----------
@app.get("/api/experts")
def list_experts():
    return [{"id": 1, "name": "Dr. Sharma", "qualification": "PhD Agronomy", "expertise": "Crop Diseases"}]

@app.post("/api/consultations")
def create_consult(data: ConsultIn, user=Depends(get_current_user), db: Session = Depends(get_db)):
    c = Consultation(user_id=user.id, expert_id=data.expert_id, question=data.question)
    db.add(c); db.commit(); db.refresh(c)
    return {"id": c.id, "status": c.status}

@app.get("/api/consultations")
def list_consults(user=Depends(get_current_user), db: Session = Depends(get_db)):
    cs = db.query(Consultation).filter(Consultation.user_id == user.id).all()
    return [{"id": c.id, "question": c.question, "response": c.response, "status": c.status} for c in cs]

# ---------- Community ----------
@app.get("/api/community/posts")
def list_posts(db: Session = Depends(get_db)):
    ps = db.query(CommunityPost).order_by(CommunityPost.created_at.desc()).all()
    return [{"id": p.id, "content": p.content, "likes": p.likes, "created_at": p.created_at.isoformat()} for p in ps]

@app.post("/api/community/posts")
def create_post(data: PostIn, user=Depends(get_current_user), db: Session = Depends(get_db)):
    p = CommunityPost(user_id=user.id, content=data.content)
    db.add(p); db.commit(); db.refresh(p)
    return {"id": p.id}

# ---------- Admin ----------
@app.get("/api/admin/overview")
def admin_overview(user=Depends(get_current_user), db: Session = Depends(get_db)):
    if user.role != "admin": raise HTTPException(403, "Forbidden")
    return {"users": db.query(User).count(), "detections": db.query(Detection).count(), "crops": db.query(Crop).count(), "diseases": db.query(Disease).count()}

@app.get("/api/health")
def health():
    return {"status": "ok"}
