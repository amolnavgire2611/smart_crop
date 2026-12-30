from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database.database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String)
    role = Column(String, default="farmer")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    profile = relationship("UserProfile", back_populates="user", uselist=False)
    farms = relationship("Farm", back_populates="owner")
    detections = relationship("Detection", back_populates="user")

class UserProfile(Base):
    __tablename__ = "user_profiles"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    phone = Column(String)
    location = Column(String)
    language = Column(String, default="en")
    user = relationship("User", back_populates="profile")

class Farm(Base):
    __tablename__ = "farms"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    name = Column(String)
    location = Column(String)
    area = Column(Float)
    soil_type = Column(String)
    crop = Column(String)
    sowing_date = Column(String)
    harvest_date = Column(String)
    irrigation_type = Column(String)
    growth_stage = Column(String)
    owner = relationship("User", back_populates="farms")

class Crop(Base):
    __tablename__ = "crops"
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True)
    description = Column(Text)
    growing_conditions = Column(Text)
    soil_requirements = Column(Text)
    irrigation = Column(Text)
    common_diseases = Column(Text)
    pests = Column(Text)
    prevention = Column(Text)
    harvesting = Column(Text)
    image_url = Column(String)

class Disease(Base):
    __tablename__ = "diseases"
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True)
    scientific_name = Column(String)
    affected_crops = Column(Text)
    symptoms = Column(Text)
    causes = Column(Text)
    spread = Column(Text)
    prevention = Column(Text)
    treatment = Column(Text)
    image_url = Column(String)

class Detection(Base):
    __tablename__ = "detections"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    crop_name = Column(String)
    disease_name = Column(String)
    status = Column(String)
    confidence = Column(Float)
    image_path = Column(String)
    model_version = Column(String, default="1.0")
    created_at = Column(DateTime, default=datetime.utcnow)
    user = relationship("User", back_populates="detections")

class Notification(Base):
    __tablename__ = "notifications"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    title = Column(String)
    message = Column(Text)
    type = Column(String)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class Consultation(Base):
    __tablename__ = "consultations"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    expert_id = Column(Integer)
    question = Column(Text)
    response = Column(Text)
    status = Column(String, default="pending")
    created_at = Column(DateTime, default=datetime.utcnow)

class CommunityPost(Base):
    __tablename__ = "community_posts"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    content = Column(Text)
    image_url = Column(String)
    likes = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
