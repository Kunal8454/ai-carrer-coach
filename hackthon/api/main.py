import os
import json
import joblib
import numpy as np
import requests
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
from .database import save_prediction, get_history, get_stats, save_feedback

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_DIR = os.path.join(BASE_DIR, "models")

app = FastAPI(
    title="CropAI API",
    description="AI-Driven Automated Crop Type & Soil Analysis - REST API",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

_model = None
_scaler = None
_le = None
_rf_model = None
_ensemble_model = None
_feature_names = None


def load_models():
    global _model, _scaler, _le, _rf_model, _ensemble_model, _feature_names
    if _model is not None:
        return
    try:
        _scaler = joblib.load(os.path.join(MODEL_DIR, "scaler.pkl"))
        _le = joblib.load(os.path.join(MODEL_DIR, "label_encoder.pkl"))
    except Exception:
        pass
    try:
        _ensemble_model = joblib.load(os.path.join(MODEL_DIR, "ensemble_model.pkl"))
        _scaler = joblib.load(os.path.join(MODEL_DIR, "ensemble_scaler.pkl"))
        _le = joblib.load(os.path.join(MODEL_DIR, "label_encoder.pkl"))
        _feature_names = joblib.load(os.path.join(MODEL_DIR, "feature_names.pkl"))
    except Exception:
        _feature_names = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]
    try:
        _rf_model = joblib.load(os.path.join(MODEL_DIR, "best_model.pkl"))
    except Exception:
        _rf_model = None
    _model = _ensemble_model or _rf_model


@app.on_event("startup")
def startup():
    load_models()


class PredictRequest(BaseModel):
    N: float
    P: float
    K: float
    temperature: float
    humidity: float
    ph: float
    rainfall: float


SOIL_RANGES = {
    "N": {"good": (80, 150), "moderate": (50, 80)},
    "P": {"good": (60, 150), "moderate": (30, 60)},
    "K": {"good": (60, 200), "moderate": (30, 60)},
    "pH": {"good": (6.0, 7.5), "moderate": (5.5, 8.0)},
    "Rainfall": {"good": (100, 250), "moderate": (50, 100)},
}


def assess_soil(key, value):
    if key not in SOIL_RANGES:
        return "Unknown"
    g = SOIL_RANGES[key]["good"]
    m = SOIL_RANGES[key]["moderate"]
    if g[0] <= value <= g[1]:
        return "Good"
    elif m[0] <= value <= m[1]:
        return "Moderate"
    return "Poor"


@app.get("/health")
def health():
    return {"status": "healthy", "model_loaded": _model is not None}


@app.post("/predict")
def predict(req: PredictRequest):
    if _model is None:
        raise HTTPException(500, "Model not loaded")

    features_raw = np.array([[req.N, req.P, req.K, req.temperature,
                              req.humidity, req.ph, req.rainfall]])

    if _ensemble_model is not None and _feature_names is not None:
        n_p = req.N / (req.P + 1)
        n_k = req.N / (req.K + 1)
        p_k = req.P / (req.K + 1)
        nk_total = req.N + req.P + req.K
        if req.temperature > 25 and req.humidity > 70:
            cz = "Tropical_Humid"
        elif req.temperature > 25:
            cz = "Tropical_Dry"
        elif 15 <= req.temperature <= 25:
            cz = "Temperate"
        else:
            cz = "Cool"
        if req.ph < 5.5:
            st = "Acidic"
        elif req.ph <= 7.5:
            st = "Neutral"
        else:
            st = "Alkaline"

        feat_dict = {
            "N": req.N, "P": req.P, "K": req.K,
            "temperature": req.temperature, "humidity": req.humidity,
            "ph": req.ph, "rainfall": req.rainfall,
            "N_P_ratio": n_p, "N_K_ratio": n_k, "P_K_ratio": p_k,
            "NK_total": nk_total,
        }
        for zone in ["Tropical_Humid", "Tropical_Dry", "Temperate", "Cool"]:
            feat_dict[f"climate_zone_{zone}"] = 1 if cz == zone else 0
        for soil in ["Acidic", "Neutral", "Alkaline"]:
            feat_dict[f"soil_type_{soil}"] = 1 if st == soil else 0

        row = [feat_dict.get(f, 0) for f in _feature_names]
        features = _scaler.transform([row])
        model_used = _ensemble_model
    else:
        features = _scaler.transform(features_raw)
        model_used = _model

    pred = model_used.predict(features)[0]
    crop = _le.inverse_transform([pred])[0]

    confidence = None
    top_3 = []
    if hasattr(model_used, "predict_proba"):
        probs = model_used.predict_proba(features)[0]
        confidence = float(probs[pred])
        top3_idx = np.argsort(probs)[::-1][:3]
        top_3 = [{"crop": _le.inverse_transform([i])[0], "probability": round(float(probs[i]), 4)}
                 for i in top3_idx]

    soil_health = {
        "N": {"value": req.N, "status": assess_soil("N", req.N)},
        "P": {"value": req.P, "status": assess_soil("P", req.P)},
        "K": {"value": req.K, "status": assess_soil("K", req.K)},
        "pH": {"value": req.ph, "status": assess_soil("pH", req.ph)},
        "Rainfall": {"value": req.rainfall, "status": assess_soil("Rainfall", req.rainfall)},
    }

    pred_id = save_prediction(req.N, req.P, req.K, req.temperature, req.humidity,
                              req.ph, req.rainfall, crop, confidence, top_3)

    return {
        "id": pred_id,
        "recommended_crop": crop,
        "confidence": confidence,
        "top_3": top_3,
        "soil_health": soil_health,
    }


@app.get("/models")
def model_comparison():
    results = {}
    for fname in ["metrics.json", "ensemble_metrics.json"]:
        path = os.path.join(MODEL_DIR, fname)
        if os.path.exists(path):
            with open(path) as f:
                data = json.load(f)
            results[fname] = data
    return results


@app.get("/crops")
def list_crops():
    if _le is not None:
        return {"crops": list(_le.classes_), "count": len(_le.classes_)}
    return {"crops": [], "count": 0}


@app.get("/weather")
def get_weather(lat: float = Query(20.59), lon: float = Query(78.96)):
    api_key = os.environ.get("OPENWEATHER_API_KEY", "demo")
    if api_key == "demo":
        return {
            "note": "Set OPENWEATHER_API_KEY env variable for real data",
            "lat": lat, "lon": lon,
            "mock": True,
            "temperature": 28.5, "humidity": 72.0,
            "weather": "Partly Cloudy", "rainfall_mm": 12.5,
            "soil_moisture_estimate": "Moderate",
            "recommendation": "Weather data requires OPENWEATHER_API_KEY environment variable"
        }
    try:
        url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={api_key}&units=metric"
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        return {
            "lat": lat, "lon": lon, "mock": False,
            "temperature": data["main"]["temp"],
            "humidity": data["main"]["humidity"],
            "weather": data["weather"][0]["description"],
            "rainfall_mm": data.get("rain", {}).get("1h", 0),
            "location": data.get("name", "Unknown"),
        }
    except Exception as e:
        raise HTTPException(500, f"Weather API error: {e}")


@app.get("/ndvi")
def get_ndvi(lat: float = Query(20.59), lon: float = Query(78.96)):
    np.random.seed(int(lat * 100 + lon) % 2**31)
    ndvi_val = round(np.random.uniform(0.2, 0.8), 3)
    soil_moisture = round(np.random.uniform(0.15, 0.65), 3)
    return {
        "lat": lat, "lon": lon,
        "ndvi": ndvi_val,
        "ndvi_interpretation": "Dense vegetation" if ndvi_val > 0.6
                               else "Moderate vegetation" if ndvi_val > 0.3
                               else "Sparse vegetation",
        "soil_moisture_index": soil_moisture,
        "soil_moisture_interpretation": "High moisture" if soil_moisture > 0.5
                                        else "Moderate moisture" if soil_moisture > 0.3
                                        else "Low moisture",
        "note": "Mock Sentinel-2 data. For production, integrate Copernicus Data Hub OAuth API.",
        "data_source": "Sentinel-2 (simulated)",
        "recommendation_for_crop": "Suitable for water-intensive crops" if soil_moisture > 0.4
                                    else "Consider drought-resistant crops"
    }


@app.get("/history")
def history(limit: int = Query(50, le=200)):
    return {"predictions": get_history(limit)}


@app.get("/stats")
def stats():
    return get_stats()


class FeedbackRequest(BaseModel):
    prediction_id: int
    was_correct: bool
    actual_crop: Optional[str] = None


@app.post("/feedback")
def feedback(req: FeedbackRequest):
    save_feedback(req.prediction_id, req.was_correct, req.actual_crop)
    return {"status": "saved"}
