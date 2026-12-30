# AI Model Documentation

## Current state
`ml/inference/classifier.py` is a **deterministic placeholder** (color histogram + edge heuristics), not a trained TensorFlow/Keras model. `MODEL_VERSION = "1.0.0-deterministic"`.

Supported classes (9): Tomato/Potato/Corn × {Healthy, Early Blight, Late Blight/Common Rust/Northern Leaf Blight}.

## How to replace with a real model
1. Train a MobileNetV2/EfficientNet transfer-learning model on a labeled leaf-disease dataset.
2. Export to `ml/models/crop_disease_mobilenetv2.h5` (or ONNX/TensorFlow SavedModel).
3. Replace `predict_image(image)` in `ml/inference/classifier.py` to load the model (`tf.keras.models.load_model`) and return the structured dict used by the API (crop_name, disease_name, status, confidence, model_version, description, symptoms, prevention, treatment, candidates).
4. Add Grad-CAM (`ml/explainability/`), confidence calibration, and precision/recall/F1 evaluation (`ml/evaluation/`).
5. Update `MODEL_VERSION` and store per-detection `model_version` (already persisted in `detections.model_version`).

## Honest limits
- No trained model is bundled. Do not present predictions as guaranteed diagnoses.
- Placeholder may misclassify non-leaf images; low-confidence results should prompt expert consultation.
