"""Model configuration and disease knowledge base.

Defines the supported crop-disease classes, descriptive metadata, and the
default "no model configured" behavior. When a real trained model file is
dropped in, only the loader needs to change; the class list and metadata
stay the same.
"""

import os
from dataclasses import dataclass
from typing import Dict, List

# Supported classes: (crop, disease_or_healthy)
CLASS_LABELS: List[str] = [
    "Tomato__Healthy",
    "Tomato__Early Blight",
    "Tomato__Late Blight",
    "Potato__Healthy",
    "Potato__Early Blight",
    "Potato__Late Blight",
    "Corn__Healthy",
    "Corn__Common Rust",
    "Corn__Northern Leaf Blight",
]

CLASS_INDEX: Dict[str, int] = {label: i for i, label in enumerate(CLASS_LABELS)}

# Model version and artifact.
MODEL_VERSION = "2.0.0-mobilenetv2"
MODEL_PATH = os.getenv("MODEL_PATH", "ml/models/crop_disease_mobilenetv2.h5")
IMAGE_SIZE = (224, 224)
# Input scaling: match your training pipeline (0-1 or -1..1)
MODEL_INPUT_SCALE = os.getenv("MODEL_INPUT_SCALE", "01")  # "01" | "-11"
# Below this confidence the API flags the result as "uncertain".
UNCERTAIN_CONFIDENCE = float(os.getenv("UNCERTAIN_CONFIDENCE", "0.50"))


@dataclass
class DiseaseInfo:
    name: str
    crop: str
    status: str  # "healthy" or "infected"
    description: str
    symptoms: str
    prevention: str
    treatment: str


DISEASE_INFO: Dict[str, DiseaseInfo] = {
    "Tomato__Healthy": DiseaseInfo(
        name="Healthy",
        crop="Tomato",
        status="healthy",
        description="The tomato leaf appears healthy with no visible disease symptoms.",
        symptoms="No visible disease symptoms.",
        prevention="Continue regular monitoring and good cultural practices.",
        treatment="No treatment needed.",
    ),
    "Tomato__Early Blight": DiseaseInfo(
        name="Early Blight",
        crop="Tomato",
        status="infected",
        description="Early blight is a fungal disease caused by Alternaria solani, common on tomato and potato.",
        symptoms="Brown spots with concentric rings on older leaves; yellowing around lesions.",
        prevention="Rotate crops, improve airflow, avoid overhead watering, remove infected debris.",
        treatment="Confirm locally; use only locally registered fungicides as directed.",
    ),
    "Tomato__Late Blight": DiseaseInfo(
        name="Late Blight",
        crop="Tomato",
        status="infected",
        description="Late blight is a fast-spreading oomycete disease (Phytophthora infestans) favored by cool, wet weather.",
        symptoms="Dark water-soaked lesions that enlarge rapidly; pale growth may appear under humid conditions.",
        prevention="Use healthy planting material, scout during wet weather, remove infected plants safely.",
        treatment="Seek prompt local confirmation; follow local disease alerts and registered labels.",
    ),
    "Potato__Healthy": DiseaseInfo(
        name="Healthy",
        crop="Potato",
        status="healthy",
        description="The potato leaf appears healthy with no visible disease symptoms.",
        symptoms="No visible disease symptoms.",
        prevention="Continue regular monitoring and good cultural practices.",
        treatment="No treatment needed.",
    ),
    "Potato__Early Blight": DiseaseInfo(
        name="Early Blight",
        crop="Potato",
        status="infected",
        description="Early blight (Alternaria solani) affects potato leaves with concentric ring spots.",
        symptoms="Brown spots with concentric rings; yellowing can spread around lesions.",
        prevention="Rotate crops, improve airflow, avoid overhead watering, remove infected debris.",
        treatment="Confirm locally; use only locally registered fungicides as directed.",
    ),
    "Potato__Late Blight": DiseaseInfo(
        name="Late Blight",
        crop="Potato",
        status="infected",
        description="Late blight (Phytophthora infestans) is a serious potato disease favored by cool, wet conditions.",
        symptoms="Dark water-soaked lesions; rapid spread under humid conditions.",
        prevention="Use healthy seed tubers, scout during wet weather, remove infected plants.",
        treatment="Seek prompt local confirmation; follow registered product labels.",
    ),
    "Corn__Healthy": DiseaseInfo(
        name="Healthy",
        crop="Corn",
        status="healthy",
        description="The corn leaf appears healthy with no visible disease symptoms.",
        symptoms="No visible disease symptoms.",
        prevention="Continue regular monitoring and good cultural practices.",
        treatment="No treatment needed.",
    ),
    "Corn__Common Rust": DiseaseInfo(
        name="Common Rust",
        crop="Corn",
        status="infected",
        description="Common rust (Puccinia sorghi) is a fungal disease of corn causing powdery pustules.",
        symptoms="Raised orange-brown powdery pustules on both leaf surfaces.",
        prevention="Choose locally resistant hybrids, scout fields, manage volunteer corn.",
        treatment="Confirm rust and severity with a local specialist before treatment.",
    ),
    "Corn__Northern Leaf Blight": DiseaseInfo(
        name="Northern Leaf Blight",
        crop="Corn",
        status="infected",
        description="Northern leaf blight (Exserohilum turcicum) causes long cigar-shaped lesions on corn leaves.",
        symptoms="Long, gray-green to tan cigar-shaped lesions on leaves.",
        prevention="Rotate crops, manage infected residue, use locally resistant hybrids.",
        treatment="Confirm symptoms locally and follow regional recommendations.",
    ),
}

# Image analysis thresholds for deterministic classification.
# These are heuristic starting points and should be recalibrated with real data.
HEALTHY_GREEN_MIN = 0.25      # minimum fraction of green-ish pixels for "healthy"
BLIGHT_BROWN_MIN = 0.10       # minimum brown-ish fraction suggesting blight
RUST_ORANGE_MIN = 0.06        # minimum orange-ish fraction suggesting rust
LESION_EDGE_MIN = 0.03        # minimum edge density suggesting lesion presence