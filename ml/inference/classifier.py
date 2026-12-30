"""Deterministic crop-disease image classifier.

Analyzes a leaf image using PIL + numpy feature extraction (color
histograms, hue distribution, edge/texture density) and maps the result
to one of the supported crop-disease classes.

This is a placeholder inference engine. Replace ``predict_image`` with a
real TensorFlow/Keras or PyTorch model loader when a trained model file
becomes available.
"""

from __future__ import annotations

import math
import os
from io import BytesIO
from typing import Tuple, Optional

import numpy as np
from PIL import Image, ImageFilter

from .model_config import (
    BLIGHT_BROWN_MIN,
    CLASS_INDEX,
    CLASS_LABELS,
    DiseaseInfo,
    DISEASE_INFO,
    HEALTHY_GREEN_MIN,
    IMAGE_SIZE,
    LESION_EDGE_MIN,
    MODEL_INPUT_SCALE,
    MODEL_PATH,
    MODEL_VERSION,
    RUST_ORANGE_MIN,
    UNCERTAIN_CONFIDENCE,
)

__all__ = ["predict_image", "MODEL_VERSION", "MODEL_SOURCE"]


def _scale_image(arr: np.ndarray) -> np.ndarray:
    """Scale pixel array to the range the model was trained with."""
    if MODEL_INPUT_SCALE == "-11":
        return arr * 2.0 - 1.0
    return arr


# --- Real TensorFlow/Keras model loader (lazy, cached) -------------------------
_tf_model = None
_tf_loaded = False
MODEL_SOURCE = "heuristic"  # updated by _load_model


def _load_model() -> Tuple[Optional[object], str]:
    """Load the real Keras model if a file exists and TensorFlow is available.

    Returns (model_or_None, source). Falls back to (None, "heuristic") when no
    trained artifact is present or TensorFlow is not installed, so the
    application keeps running without a bundled model.
    """
    global _tf_model, _tf_loaded, MODEL_SOURCE
    if _tf_loaded:
        return _tf_model, MODEL_SOURCE
    _tf_loaded = True
    if not MODEL_PATH or not os.path.exists(MODEL_PATH):
        MODEL_SOURCE = "heuristic"
        return None, MODEL_SOURCE
    try:
        import tensorflow as tf  # optional dependency
        _tf_model = tf.keras.models.load_model(MODEL_PATH)
        MODEL_SOURCE = "tensorflow"
        return _tf_model, MODEL_SOURCE
    except Exception:
        # If TensorFlow/artifact is broken, fall back to heuristic.
        _tf_model = None
        MODEL_SOURCE = "heuristic"
        return None, MODEL_SOURCE


def _predict_with_tf(model, image: Image.Image):
    """Run the real model and return (probs, source)."""
    img = image.convert("RGB").resize(IMAGE_SIZE, Image.Resampling.BILINEAR)
    arr = np.asarray(img, dtype=np.float32) / 255.0
    arr = _scale_image(arr)
    batch = np.expand_dims(arr, axis=0)
    probs = np.asarray(model.predict(batch, verbose=0)).ravel()
    return probs, "tensorflow"


def _to_rgb_array(image: Image.Image) -> np.ndarray:
    """Convert a PIL image to a normalized float RGB array (H, W, 3) in [0, 1]."""
    img = image.convert("RGB").resize(IMAGE_SIZE, Image.Resampling.BILINEAR)
    arr = np.asarray(img, dtype=np.float32) / 255.0
    return arr


def _rgb_to_hsv(arr: np.ndarray) -> np.ndarray:
    """Convert RGB array [0,1] to HSV array. H in [0,1], S/V in [0,1]."""
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
    maxc = np.max(arr, axis=-1)
    minc = np.min(arr, axis=-1)
    v = maxc
    epsilon = 1e-8
    s = np.where(maxc > epsilon, (maxc - minc) / (maxc + epsilon), 0.0)

    h = np.zeros_like(maxc)
    mask = maxc > epsilon
    rc = np.where(maxc > epsilon, (maxc - r) / (maxc - minc + epsilon), 0.0)
    gc = np.where(maxc > epsilon, (maxc - g) / (maxc - minc + epsilon), 0.0)
    bc = np.where(maxc > epsilon, (maxc - b) / (maxc - minc + epsilon), 0.0)

    h = np.where(mask & (maxc == r), bc - gc, h)
    h = np.where(mask & (maxc == g), 2.0 + rc - bc, h)
    h = np.where(mask & (maxc == b), 4.0 + gc - rc, h)
    h = (h / 6.0) % 1.0
    return np.stack([h, s, v], axis=-1)


def _fraction_in_range(arr: np.ndarray, low: float, high: float) -> float:
    """Fraction of pixels whose value is within [low, high] along axis -1."""
    mask = (arr[..., 0] >= low) & (arr[..., 0] < high)
    return float(np.mean(mask))


def _edge_density(image: Image.Image) -> float:
    """Edge density using a simple Sobel-like filter on the grayscale image."""
    gray = image.convert("L").resize(IMAGE_SIZE, Image.Resampling.BILINEAR)
    arr = np.asarray(gray, dtype=np.float32) / 255.0

    dx = np.abs(np.diff(arr, axis=1))
    dy = np.abs(np.diff(arr, axis=0))

    dx = np.pad(dx, ((0, 0), (0, 1)), mode="edge")
    dy = np.pad(dy, ((0, 1), (0, 0)), mode="edge")

    edges = np.maximum(dx, dy)
    return float(np.mean(edges > 0.12))


def _extract_features(image: Image.Image) -> dict:
    """Extract interpretable features from a leaf image."""
    arr = _to_rgb_array(image)
    hsv = _rgb_to_hsv(arr)

    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]

    green_mask = (h >= 0.20) & (h <= 0.50) & (s > 0.20) & (v > 0.20)
    green_fraction = float(np.mean(green_mask))

    yellow_mask = (h >= 0.10) & (h < 0.20) & (s > 0.20) & (v > 0.25)
    yellow_fraction = float(np.mean(yellow_mask))

    brown_mask = ((h < 0.08) | (h > 0.90)) & (s > 0.25) & (v > 0.15) & (v < 0.70)
    brown_fraction = float(np.mean(brown_mask))

    orange_mask = (h >= 0.04) & (h < 0.12) & (s > 0.30) & (v > 0.30)
    orange_fraction = float(np.mean(orange_mask))

    dark_mask = v < 0.12
    dark_fraction = float(np.mean(dark_mask))

    edge_density = _edge_density(image)

    mean_saturation = float(np.mean(s))
    mean_value = float(np.mean(v))

    return {
        "green_fraction": green_fraction,
        "yellow_fraction": yellow_fraction,
        "brown_fraction": brown_fraction,
        "orange_fraction": orange_fraction,
        "dark_fraction": dark_fraction,
        "edge_density": edge_density,
        "mean_saturation": mean_saturation,
        "mean_value": mean_value,
    }


def _score_class(features: dict, class_label: str) -> float:
    """Score how well features match a given class label. Higher = better match."""
    crop, _, disease = class_label.partition("__")
    f = features

    green = f["green_fraction"]
    brown = f["brown_fraction"]
    orange = f["orange_fraction"]
    yellow = f["yellow_fraction"]
    dark = f["dark_fraction"]
    edges = f["edge_density"]
    sat = f["mean_saturation"]

    if disease == "Healthy":
        score = green * 1.5
        score -= brown * 2.0
        score -= orange * 2.0
        score -= dark * 1.5
        score += max(0.0, sat - 0.30) * 0.5
        return score

    if disease == "Early Blight":
        score = brown * 3.0
        score += edges * 1.0
        score += dark * 0.5
        score -= green * 0.5
        return score

    if disease == "Late Blight":
        score = dark * 3.0
        score += edges * 1.5
        score += brown * 1.0
        score -= green * 0.5
        return score

    if disease == "Common Rust":
        score = orange * 4.0
        score += edges * 0.5
        score -= green * 0.3
        return score

    if disease == "Northern Leaf Blight":
        score = brown * 2.0
        score += edges * 1.5
        score += yellow * 0.5
        score -= green * 0.5
        return score

    return 0.0


def _softmax(scores: np.ndarray) -> np.ndarray:
    """Numerically stable softmax."""
    scores = scores - np.max(scores)
    exp_scores = np.exp(scores)
    return exp_scores / np.sum(exp_scores)


def predict_image(image: Image.Image) -> dict:
    """Run inference on a PIL image and return a structured prediction.

    Prefers a real TensorFlow/Keras model (when MODEL_PATH exists and TF is
    installed); otherwise falls back to the deterministic heuristic.

    Returns a dict with keys:
        crop_name, disease_name, status, confidence, model_version, source,
        description, symptoms, prevention, treatment, candidates, raw_features
    """
    model, source = _load_model()

    if model is not None:
        try:
            probs, src = _predict_with_tf(model, image)
            source = src
            return _format_result(probs, source, image, raw_features={})
        except Exception:
            source = "heuristic"

    # Heuristic fallback
    features = _extract_features(image)
    scores = np.array([_score_class(features, label) for label in CLASS_LABELS], dtype=np.float64)
    probs = _softmax(scores)
    return _format_result(probs, "heuristic", image, raw_features=features)


def _format_result(probs, source, image, raw_features=None) -> dict:
    probs = np.asarray(probs, dtype=np.float64)
    top_idx = int(np.argmax(probs))
    top_label = CLASS_LABELS[top_idx]
    top_confidence = float(probs[top_idx])

    crop, _, disease = top_label.partition("__")
    info = DISEASE_INFO.get(top_label)
    if info is None:
        info = DiseaseInfo(name=disease or "Unknown", crop=crop, status="uncertain",
                           description="Model confidence too low for a reliable diagnosis.",
                           symptoms="Consult an expert.",
                           prevention="Consult a local agricultural expert.",
                           treatment="Consult a local agricultural expert before applying any product.")

    top3_idx = np.argsort(probs)[::-1][:3]
    candidates = []
    for idx in top3_idx:
        label = CLASS_LABELS[int(idx)]
        c, _, d = label.partition("__")
        candidates.append({
            "name": f"{c} - {d}" if d != "Healthy" else f"{c} (healthy)",
            "confidence": float(probs[int(idx)]),
        })

    status = info.status
    if top_confidence < UNCERTAIN_CONFIDENCE:
        status = "uncertain"

    return {
        "crop_name": crop,
        "disease_name": disease,
        "status": status,
        "confidence": round(top_confidence, 4),
        "model_version": MODEL_VERSION,
        "source": source,
        "description": info.description,
        "symptoms": info.symptoms,
        "prevention": info.prevention,
        "treatment": info.treatment,
        "candidates": candidates,
        "raw_features": raw_features or {},
    }