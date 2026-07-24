import os
import re
import joblib
import numpy as np
from fastapi import APIRouter, Request, Response
from fastapi.responses import Response as RawResponse

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_DIR = os.path.join(BASE_DIR, "models")

router = APIRouter(prefix="/bot", tags=["WhatsApp Bot"])

_model = None
_scaler = None
_le = None
_feature_names = None


_ensemble_model = None


def _load():
    global _model, _scaler, _le, _feature_names, _ensemble_model
    if _model is not None:
        return
    try:
        _ensemble_model = joblib.load(os.path.join(MODEL_DIR, "ensemble_model.pkl"))
        _scaler = joblib.load(os.path.join(MODEL_DIR, "ensemble_scaler.pkl"))
        _le = joblib.load(os.path.join(MODEL_DIR, "label_encoder.pkl"))
        _feature_names = joblib.load(os.path.join(MODEL_DIR, "feature_names.pkl"))
        _model = _ensemble_model
    except Exception:
        try:
            _model = joblib.load(os.path.join(MODEL_DIR, "best_model.pkl"))
            _scaler = joblib.load(os.path.join(MODEL_DIR, "scaler.pkl"))
            _le = joblib.load(os.path.join(MODEL_DIR, "label_encoder.pkl"))
            _feature_names = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]
        except Exception:
            _model = None


PARAM_MAP = {
    "N": ["n", "nitrogen", "nitrogen(n)", "n("],
    "P": ["p", "phosphorus", "phosphorus(p)", "p("],
    "K": ["k", "potassium", "potassium(k)", "k("],
    "temperature": ["temp", "temperature", "temp(", "temperature("],
    "humidity": ["humidity", "hum", "humidity(", "hum("],
    "ph": ["ph", "ph(", "phvalue", "phlevel"],
    "rainfall": ["rain", "rainfall", "rainfall(", "rain("],
}

HINTI_MAP = {
    "N": ["n", "nitrogen", "नाइट्रोजन", "न", "नाइट्रोजन(n)"],
    "P": ["p", "phosphorus", "फॉस्फोरस", "फास्फोरस", "पी"],
    "K": ["k", "potassium", "पोटैशियम", "पोटाशियम", "के"],
    "temperature": ["temp", "temperature", "तापमान", "टेम्प"],
    "humidity": ["humidity", "hum", "नमी", "humidity(", "आर्द्रता"],
    "ph": ["ph", "पीएच", "phlevel"],
    "rainfall": ["rain", "rainfall", "बारिश", "वर्षा", "रेन"],
}


def parse_params(text):
    text_lower = text.lower().strip()
    params = {}
    num_pattern = r"(\d+\.?\d*)"

    all_keys = {}
    for key, aliases in PARAM_MAP.items():
        for a in aliases:
            all_keys[a] = key
    for key, aliases in HINTI_MAP.items():
        for a in aliases:
            all_keys[a] = key

    pairs = re.findall(r"([\w\u0900-\u097F]+)\s*[:=]?\s*" + num_pattern, text_lower)
    if not pairs:
        pairs = re.findall(r"([\w\u0900-\u097F]+)\s+" + num_pattern, text_lower)

    for label, value in pairs:
        label = label.strip().rstrip("(").rstrip(":")
        if label in all_keys:
            params[all_keys[label]] = float(value)

    if len(params) < 7:
        numbers = re.findall(num_pattern, text_lower)
        if len(numbers) >= 7:
            order = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]
            for i, val in enumerate(numbers[:7]):
                params[order[i]] = float(val)

    return params


def build_features(params):
    _load()
    if _model is None:
        return None, "Model not available"

    req_fields = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]
    for f in req_fields:
        if f not in params:
            return None, f"Missing parameter: {f}"

    N, P, K = params["N"], params["P"], params["K"]
    temperature, humidity, ph, rainfall = params["temperature"], params["humidity"], params["ph"], params["rainfall"]

    if _feature_names and len(_feature_names) > 7:
        n_p = N / (P + 1)
        n_k = N / (K + 1)
        p_k = P / (K + 1)
        nk_total = N + P + K
        if temperature > 25 and humidity > 70:
            cz = "Tropical_Humid"
        elif temperature > 25:
            cz = "Tropical_Dry"
        elif 15 <= temperature <= 25:
            cz = "Temperate"
        else:
            cz = "Cool"
        if ph < 5.5:
            st = "Acidic"
        elif ph <= 7.5:
            st = "Neutral"
        else:
            st = "Alkaline"

        feat_dict = {
            "N": N, "P": P, "K": K, "temperature": temperature,
            "humidity": humidity, "ph": ph, "rainfall": rainfall,
            "N_P_ratio": n_p, "N_K_ratio": n_k, "P_K_ratio": p_k, "NK_total": nk_total,
        }
        for zone in ["Tropical_Humid", "Tropical_Dry", "Temperate", "Cool"]:
            feat_dict[f"climate_zone_{zone}"] = 1 if cz == zone else 0
        for soil in ["Acidic", "Neutral", "Alkaline"]:
            feat_dict[f"soil_type_{soil}"] = 1 if st == soil else 0

        row = [feat_dict.get(f, 0) for f in _feature_names]
        features = _scaler.transform([row])
    else:
        features = _scaler.transform([[N, P, K, temperature, humidity, ph, rainfall]])

    pred = _model.predict(features)[0]
    crop = _le.inverse_transform([pred])[0]

    confidence = None
    if hasattr(_model, "predict_proba"):
        probs = _model.predict_proba(features)[0]
        confidence = float(probs[pred])
        top3_idx = np.argsort(probs)[::-1][:3]
        top3 = [( _le.inverse_transform([i])[0], round(float(probs[i]), 4)) for i in top3_idx]
    else:
        top3 = [(crop, None)]

    return {
        "crop": crop,
        "confidence": confidence,
        "top_3": top3,
        "params": params,
    }, None


@router.post("/webhook")
async def webhook(request: Request):
    form_data = await request.form()
    body = form_data.get("Body", "")
    from_number = form_data.get("From", "")

    params = parse_params(body)

    if len(params) >= 7:
        result, error = build_features(params)
        if error:
            msg = f"Error: {error}"
        else:
            crop = result["crop"]
            conf = result["confidence"]
            top3 = result["top_3"]

            msg_lines = [
                f"*CropAI Recommendation*",
                f"",
                f"*Best Crop:* {crop.title()}",
            ]
            if conf:
                msg_lines.append(f"*Confidence:* {conf*100:.1f}%")
            msg_lines.append("")
            msg_lines.append("*Top 3 Alternatives:*")
            for c, p in top3[1:]:
                if p:
                    msg_lines.append(f"  - {c.title()} ({p*100:.1f}%)")
                else:
                    msg_lines.append(f"  - {c.title()}")
            msg_lines.append("")
            msg_lines.append("_Powered by CropAI_")
            msg = "\n".join(msg_lines)
    else:
        msg = (
            "*CropAI - Smart Crop Advisor*\n\n"
            "Send soil parameters in any format:\n\n"
            "*Format 1:*\n"
            "N 90 P 42 K 43 temp 20 humidity 82 ph 6.5 rain 202\n\n"
            "*Format 2:*\n"
            "Nitrogen: 90, Phosphorus: 42, Potassium: 43, "
            "Temperature: 20, Humidity: 82, pH: 6.5, Rainfall: 202\n\n"
            "*Hindi me bhi likho:*\n"
            "नाइट्रोजन 90 फॉस्फोरस 42 पोटैशियम 43 तापमान 20 नमी 82 पीएच 6.5 वर्षा 202\n\n"
            "_Powered by CropAI_"
        )

    twiml = f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Message>{msg}</Message>
</Response>"""
    return RawResponse(content=twiml, media_type="application/xml")


@router.get("/test")
def test_parse(text: str = "N 90 P 42 K 43 temp 20 humidity 82 ph 6.5 rain 202"):
    params = parse_params(text)
    if len(params) >= 7:
        result, error = build_features(params)
        return {"parsed": params, "result": result, "error": error}
    return {"parsed": params, "result": None, "error": "Need at least 7 parameters"}
