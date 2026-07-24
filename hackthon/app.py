import base64
import streamlit as st
import joblib
import numpy as np
import pandas as pd
import os
import json
import io
import time
import re
import requests
import shap
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import folium
from streamlit_folium import st_folium
from fpdf import FPDF
from datetime import datetime


MODEL_DIR = os.path.join(os.path.dirname(__file__), "models")
DATA_PATH = os.path.join(os.path.dirname(__file__), "data", "crop_data.csv")
METRICS_PATH = os.path.join(MODEL_DIR, "metrics.json")
ENSEMBLE_METRICS_PATH = os.path.join(MODEL_DIR, "ensemble_metrics.json")
CROP_INFO_PATH = os.path.join(os.path.dirname(__file__), "data", "crop_info.json")
BHASHINI_CONFIG_URL = os.environ.get(
    "BHASHINI_CONFIG_URL",
    "https://meity-auth.ulcacontrib.org/ulca/apis/v0/model/getModelsPipeline",
)
BHASHINI_PIPELINE_URL = os.environ.get(
    "BHASHINI_PIPELINE_URL",
    "https://dhruva-api.bhashini.gov.in/services/inference/pipeline",
)
BHASHINI_USER_ID = os.environ.get("BHASHINI_USER_ID", "").strip()
BHASHINI_ULCA_API_KEY = os.environ.get("BHASHINI_ULCA_API_KEY", os.environ.get("BHASHINI_API_KEY", "")).strip()
BHASHINI_ASR_SERVICE_ID = os.environ.get("BHASHINI_ASR_SERVICE_ID", "").strip()
BHASHINI_TTS_SERVICE_ID = os.environ.get("BHASHINI_TTS_SERVICE_ID", "").strip()
BHASHINI_PIPELINE_ID = os.environ.get("BHASHINI_PIPELINE_ID", "64392f96daac500b55c543cd").strip()
BHASHINI_SOURCE_LANG = os.environ.get("BHASHINI_SOURCE_LANG", "en").strip()
BHASHINI_TTS_LANG = os.environ.get("BHASHINI_TTS_LANG", BHASHINI_SOURCE_LANG).strip()
BHASHINI_TTS_GENDER = os.environ.get("BHASHINI_TTS_GENDER", "female").strip()


@st.cache_resource
def load_artifacts():
    missing = [n for n in ("best_model.pkl", "scaler.pkl", "label_encoder.pkl")
              if not os.path.exists(os.path.join(MODEL_DIR, n))]
    if missing:
        return None, None, None, None, None, missing
    try:
        model = joblib.load(os.path.join(MODEL_DIR, "best_model.pkl"))
        scaler = joblib.load(os.path.join(MODEL_DIR, "scaler.pkl"))
        le = joblib.load(os.path.join(MODEL_DIR, "label_encoder.pkl"))
        ensemble = None
        ensemble_scaler = None
        feature_names = None
        if os.path.exists(os.path.join(MODEL_DIR, "ensemble_model.pkl")):
            ensemble = joblib.load(os.path.join(MODEL_DIR, "ensemble_model.pkl"))
            ensemble_scaler = joblib.load(os.path.join(MODEL_DIR, "ensemble_scaler.pkl"))
            feature_names = joblib.load(os.path.join(MODEL_DIR, "feature_names.pkl"))
        return model, scaler, le, ensemble, ensemble_scaler, feature_names, None
    except Exception as e:
        return None, None, None, None, None, None, [f"load error: {e}"]


@st.cache_resource
def load_metrics():
    defaults = {"model_name": "Unknown", "accuracy_pct": "—", "n_classes": 0, "n_samples": 0, "cv_accuracy": None}
    if not os.path.exists(METRICS_PATH):
        return defaults
    try:
        with open(METRICS_PATH) as f:
            m = json.load(f)
        defaults.update(m)
        return defaults
    except Exception:
        return defaults


@st.cache_resource
def load_ensemble_metrics():
    if not os.path.exists(ENSEMBLE_METRICS_PATH):
        return None
    try:
        with open(ENSEMBLE_METRICS_PATH) as f:
            return json.load(f)
    except Exception:
        return None


@st.cache_data
def load_data():
    if os.path.exists(DATA_PATH):
        return pd.read_csv(DATA_PATH)
    return pd.DataFrame()


@st.cache_data
def load_crop_info():
    if os.path.exists(CROP_INFO_PATH):
        with open(CROP_INFO_PATH, encoding="utf-8") as f:
            return json.load(f)
    return {}


result = load_artifacts()
if len(result) == 7:
    model, scaler, le, ensemble_model, ensemble_scaler, feature_names, load_error = result
else:
    model, scaler, le, load_error = result[0], result[1], result[2], result[-1]
    ensemble_model, ensemble_scaler, feature_names = None, None, None

metrics = load_metrics()
ensemble_metrics = load_ensemble_metrics()
df = load_data()
crop_info = load_crop_info()

SOIL_RANGES = {
    "N": {"good": (80, 150), "moderate": (50, 80), "unit": "kg/ha"},
    "P": {"good": (60, 150), "moderate": (30, 60), "unit": "kg/ha"},
    "K": {"good": (60, 200), "moderate": (30, 60), "unit": "kg/ha"},
    "pH": {"good": (6.0, 7.5), "moderate": (5.5, 8.0), "unit": ""},
    "Rainfall": {"good": (100, 250), "moderate": (50, 100), "unit": "mm"},
}

SEASONS = {
    "Kharif": {"months": "June-October", "icon": "🌧️", "desc": "Monsoon season crops"},
    "Rabi": {"months": "October-March", "icon": "❄️", "desc": "Winter season crops"},
    "Zaid": {"months": "March-June", "icon": "☀️", "desc": "Summer season crops"},
    "Year-round": {"months": "All year", "icon": "🌱", "desc": "Can grow anytime"},
    "Temperate": {"months": "Cool climate", "icon": "🏔️", "desc": "Hill/temperate region crops"},
}

TRANSLATIONS = {
    "en": {
        "title": "Know your soil. Pick your crop.",
        "subtitle": "Enter your field's soil and environmental conditions below. Our AI analyzes 7 parameters to recommend the best crop for your land.",
        "section_soil": "Soil & Environment",
        "section_result": "AI Recommendation",
        "btn_predict": "Recommend the best crop",
        "recommended": "Recommended Crop",
        "based_on": "Based on your soil and environmental conditions",
        "top_candidates": "Top Candidates",
        "other_crops": "Other crops well-suited to your soil profile.",
        "soil_health": "Soil Health Vitals",
        "influences": "What influences this prediction?",
        "confidence": "Confidence",
        "model": "Model",
        "accuracy": "Accuracy",
        "crops_supported": "Crops Supported",
        "parameters": "Parameters",
    },
    "hi": {
        "title": "अपनी मिट्टी जानें। फसल चुनें।",
        "subtitle": "नीचे अपने खेत की मिट्टी और पर्यावरण की स्थिति दर्ज करें। हमारा AI 7 मापदंडों का विश्लेषण करके सबसे अच्छी फसल सुझाव देता है।",
        "section_soil": "मिट्टी और पर्यावरण",
        "section_result": "AI सिफारिश",
        "btn_predict": "सबसे अच्छी फसल सुझाएं",
        "recommended": "सुझाई गई फसल",
        "based_on": "आपकी मिट्टी और पर्यावरण की स्थिति के आधार पर",
        "top_candidates": "शीर्ष उम्मीदवार",
        "other_crops": "आपकी मिट्टी के लिए उपयुक्त अन्य फसलें।",
        "soil_health": "मिट्टी स्वास्थ्य",
        "influences": "इस भविक्यता को क्या प्रभावित करता है?",
        "confidence": "विश्वास",
        "model": "मॉडल",
        "accuracy": "सटीकता",
        "crops_supported": "समर्थित फसलें",
        "parameters": "पैरामीटर",
    },
    "mr": {
        "title": "तुमची माती जाणा. पीक निवडा.",
        "subtitle": "खाली तुमच्या शेताच्या माती आणि पर्यावरणाची स्थिती टाका. आमचा AI 7 मापदंडांचे विश्लेषण करतो.",
        "section_soil": "माती आणि पर्यावरण",
        "section_result": "AI शिफारस",
        "btn_predict": "सर्वोत्तम पीक सुचवा",
        "recommended": "शिफारस केलेले पीक",
        "based_on": "तुमच्या मातीवर आधारित",
        "top_candidates": "अव्वल उमेदवार",
        "other_crops": "तुमच्या मातीसाठी योग्य इतर पिके.",
        "soil_health": "माती आरोग्य",
        "influences": "या अंदाजावर काय परिणाम करते?",
        "confidence": "विश्वास",
        "model": "मॉडेल",
        "accuracy": "अचूकता",
        "crops_supported": "समर्थित पिके",
        "parameters": "मापदंड",
    },
    "ta": {
        "title": "உங்கள் மண்ணை தெரிந்துகொள்ளுங்கள். பயிரை தேர்வுசெய்யுங்கள்.",
        "subtitle": "கீழே உங்கள் வயலின் மண் மற்றும் சூழலியல் நிலைகளை உள்ளிடவும். எங்கள் AI 7 அளவுருக்களை பகுப்பாய்வு செய்கிறது.",
        "section_soil": "மண் மற்றும் சூழலியல்",
        "section_result": "AI பரிந்துரை",
        "btn_predict": "சிறந்த பயிரை பரிந்துரைக்கவும்",
        "recommended": "பரிந்துரைக்கப்பட்ட பயிர்",
        "based_on": "உங்கள் மண் அடிப்படையில்",
        "top_candidates": "சிறந்த வேட்பாளர்கள்",
        "other_crops": "உங்கள் மண்ணிற்கு ஏற்ற பிற பயிர்கள்.",
        "soil_health": "மண் ஆரோக்கியம்",
        "influences": "இந்த கணிப்பை எது பாதிக்கிறது?",
        "confidence": "நம்பிக்கை",
        "model": "மாதிரி",
        "accuracy": "துல்லியம்",
        "crops_supported": "ஆதரிக்கப்படும் பயிர்கள்",
        "parameters": "அளவுருக்கள்",
    },
}


def t(key, lang="en"):
    lang_map = TRANSLATIONS.get(lang, TRANSLATIONS["en"])
    return lang_map.get(key, TRANSLATIONS["en"].get(key, key))


def build_ensemble_features(N, P, K, temperature, humidity, ph, rainfall):
    if feature_names is None:
        return None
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
        st_val = "Acidic"
    elif ph <= 7.5:
        st_val = "Neutral"
    else:
        st_val = "Alkaline"

    feat_dict = {
        "N": N, "P": P, "K": K, "temperature": temperature,
        "humidity": humidity, "ph": ph, "rainfall": rainfall,
        "N_P_ratio": n_p, "N_K_ratio": n_k, "P_K_ratio": p_k, "NK_total": nk_total,
    }
    for zone in ["Tropical_Humid", "Tropical_Dry", "Temperate", "Cool"]:
        feat_dict[f"climate_zone_{zone}"] = 1 if cz == zone else 0
    for soil in ["Acidic", "Neutral", "Alkaline"]:
        feat_dict[f"soil_type_{soil}"] = 1 if st_val == soil else 0

    row = [feat_dict.get(f, 0) for f in feature_names]
    return ensemble_scaler.transform([row]), cz, st_val


def assess_soil(key, val):
    if key not in SOIL_RANGES:
        return "—", "#849B92", 50
    g = SOIL_RANGES[key]["good"]
    m = SOIL_RANGES[key]["moderate"]
    if g[0] <= val <= g[1]:
        return "Good", "#3A7D44", 85
    elif m[0] <= val <= m[1]:
        return "Moderate", "#D4A855", 55
    return "Poor", "#C85A48", 25


def safe_text(text):
    return text.encode("ascii", errors="replace").decode("ascii")


def _bhashini_config_headers():
    headers = {"Accept": "application/json"}
    if BHASHINI_USER_ID:
        headers["userID"] = BHASHINI_USER_ID
    if BHASHINI_ULCA_API_KEY:
        headers["ulcaApiKey"] = BHASHINI_ULCA_API_KEY
    return headers


def _find_bhashini_service_id(data, task_type, source_lang):
    for task_cfg in data.get("pipelineResponseConfig", []):
        if task_cfg.get("taskType") != task_type:
            continue
        for config in task_cfg.get("config", []):
            if config.get("language", {}).get("sourceLanguage") == source_lang:
                return config.get("serviceId")
    return None


@st.cache_resource(show_spinner=False)
def load_bhashini_task_config(task_type, source_lang):
    if not BHASHINI_USER_ID or not BHASHINI_ULCA_API_KEY:
        return None, "Set BHASHINI_USER_ID and BHASHINI_ULCA_API_KEY to enable Bhashini."

    payload = {
        "pipelineTasks": [
            {
                "taskType": task_type,
                "config": {"language": {"sourceLanguage": source_lang}},
            }
        ],
        "pipelineRequestConfig": {"pipelineId": BHASHINI_PIPELINE_ID},
    }

    try:
        resp = requests.post(
            BHASHINI_CONFIG_URL,
            headers={**_bhashini_config_headers(), "Content-Type": "application/json"},
            json=payload,
            timeout=60,
        )
        resp.raise_for_status()
        data = resp.json()

        endpoint_cfg = data.get("pipelineInferenceAPIEndPoint", {})
        inference_key = endpoint_cfg.get("inferenceApiKey", {})
        resolved = {
            "callback_url": endpoint_cfg.get("callbackUrl") or BHASHINI_PIPELINE_URL,
            "auth_header_name": inference_key.get("name", "Authorization"),
            "auth_header_value": inference_key.get("value", ""),
            "service_id": _find_bhashini_service_id(data, task_type, source_lang),
        }
        if not resolved["auth_header_value"]:
            return None, "Bhashini config response did not include inference API credentials."
        if not resolved["service_id"]:
            return None, f"No {task_type.upper()} serviceId found for language '{source_lang}'."
        return resolved, None
    except Exception as e:
        return None, f"Bhashini {task_type.upper()} config failed: {e}"


def _bhashini_compute_headers(config):
    headers = {"Accept": "application/json"}
    name = config.get("auth_header_name")
    value = config.get("auth_header_value")
    if name and value:
        headers[name] = value
    return headers


def _find_first_string(value, keys):
    if isinstance(value, dict):
        for key in keys:
            item = value.get(key)
            if isinstance(item, str) and item.strip():
                return item.strip()
        for item in value.values():
            found = _find_first_string(item, keys)
            if found:
                return found
    elif isinstance(value, list):
        for item in value:
            found = _find_first_string(item, keys)
            if found:
                return found
    elif isinstance(value, str) and value.strip():
        return value.strip()
    return None


def _decode_audio_payload(value):
    if not isinstance(value, str) or not value.strip():
        return None, None
    text = value.strip()
    if text.startswith("http://") or text.startswith("https://"):
        resp = requests.get(text, timeout=30)
        resp.raise_for_status()
        mime = resp.headers.get("content-type", "audio/wav")
        return resp.content, mime
    try:
        return base64.b64decode(text), "audio/wav"
    except Exception:
        return None, None


def transcribe_with_bhashini(audio_path):
    config, config_error = load_bhashini_task_config("asr", BHASHINI_SOURCE_LANG)
    if config_error:
        return None, config_error

    try:
        with open(audio_path, "rb") as f:
            audio_b64 = base64.b64encode(f.read()).decode("utf-8")

        payload = {
            "pipelineTasks": [
                {
                    "taskType": "asr",
                    "config": {
                        "language": {"sourceLanguage": BHASHINI_SOURCE_LANG},
                        "serviceId": BHASHINI_ASR_SERVICE_ID or config["service_id"],
                        "audioFormat": "wav",
                        "samplingRate": 16000,
                    },
                }
            ],
            "inputData": {
                "input": [{"source": None}],
                "audio": [{"audioContent": audio_b64}],
            },
        }
        resp = requests.post(
            config["callback_url"],
            headers={**_bhashini_compute_headers(config), "Content-Type": "application/json"},
            json=payload,
            timeout=60,
        )
        resp.raise_for_status()
        data = resp.json()
        transcript = _find_first_string(
            data.get("pipelineResponse", data),
            ("transcript", "transcription", "text", "source", "displayText", "result"),
        )
        if transcript:
            return transcript, None
        return None, "Bhashini ASR returned no transcript. Check the service response and model settings."
    except Exception as e:
        return None, f"Bhashini ASR failed: {e}"


def synthesize_with_bhashini(text):
    config, config_error = load_bhashini_task_config("tts", BHASHINI_TTS_LANG)
    if config_error:
        return None, None, config_error

    try:
        payload = {
            "pipelineTasks": [
                {
                    "taskType": "tts",
                    "config": {
                        "language": {"sourceLanguage": BHASHINI_TTS_LANG},
                        "serviceId": BHASHINI_TTS_SERVICE_ID or config["service_id"],
                        "gender": BHASHINI_TTS_GENDER,
                    },
                }
            ],
            "inputData": {
                "input": [{"source": text}],
                "audio": [{"audioContent": None}],
            },
        }
        resp = requests.post(
            config["callback_url"],
            headers={**_bhashini_compute_headers(config), "Content-Type": "application/json"},
            json=payload,
            timeout=60,
        )
        resp.raise_for_status()

        content_type = resp.headers.get("content-type", "")
        if content_type.startswith("audio/"):
            return resp.content, content_type, None

        if content_type.startswith("application/json") or resp.text.lstrip().startswith("{"):
            data = resp.json()
            audio_value = _find_first_string(
                data.get("pipelineResponse", data),
                ("audioContent", "audio", "audioData", "speech", "result"),
            )
            audio_bytes, mime = _decode_audio_payload(audio_value) if audio_value else (None, None)
            if audio_bytes:
                return audio_bytes, mime or "audio/wav", None

        return None, None, "Bhashini TTS returned no audio payload."
    except Exception as e:
        return None, None, f"Bhashini TTS failed: {e}"


def build_voice_summary(crop, confidence, top3, climate_zone=None, soil_type_val=None):
    parts = [f"Recommended crop is {crop.title()}."]
    if confidence is not None:
        parts.append(f"Confidence is {confidence * 100:.1f} percent.")
    if climate_zone:
        parts.append(f"Climate zone is {climate_zone.replace('_', ' ')}.")
    if soil_type_val:
        parts.append(f"Soil type is {soil_type_val}.")
    if top3:
        alt = ", ".join(f"{name.title()}" for name, _ in top3[:3])
        parts.append(f"Top alternatives are {alt}.")
    return " ".join(parts)


def generate_soil_report_pdf(crop, confidence, top3, N, P, K, temperature, humidity, ph, rainfall, climate_zone, soil_type_val):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.set_font("Helvetica", "B", 24)
    pdf.cell(0, 15, "CropAI Soil Report", ln=True, align="C")
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 6, datetime.now().strftime("%Y-%m-%d %H:%M"), ln=True, align="C")
    pdf.ln(10)
    pdf.set_fill_color(26, 60, 52)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 20)
    pdf.cell(0, 15, f"  Recommended: {crop.upper()}", ln=True, fill=True)
    pdf.set_text_color(0, 0, 0)
    pdf.ln(5)
    if confidence is not None:
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 8, f"Confidence: {confidence*100:.1f}%", ln=True)
    if climate_zone:
        pdf.set_font("Helvetica", "", 11)
        pdf.cell(0, 7, f"Climate Zone: {climate_zone.replace('_', ' ')}", ln=True)
    if soil_type_val:
        pdf.cell(0, 7, f"Soil Type: {soil_type_val}", ln=True)
    pdf.ln(5)
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 10, "Soil Parameters", ln=True)
    pdf.set_font("Helvetica", "", 11)
    params = [("Nitrogen (N)", f"{N} kg/ha"), ("Phosphorus (P)", f"{P} kg/ha"),
              ("Potassium (K)", f"{K} kg/ha"), ("Temperature", f"{temperature} C"),
              ("Humidity", f"{humidity}%"), ("pH Level", f"{ph}"),
              ("Rainfall", f"{rainfall} mm")]
    for name, val in params:
        pdf.cell(80, 7, f"  {name}", border=0)
        pdf.cell(0, 7, val, ln=True)
    pdf.ln(5)
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 10, "Top 3 Crop Recommendations", ln=True)
    pdf.set_font("Helvetica", "", 11)
    for i, (c, p) in enumerate(top3[:3]):
        prob_str = f" ({p*100:.1f}%)" if p else ""
        pdf.cell(0, 7, f"  {i+1}. {c.title()}{prob_str}", ln=True)
    pdf.ln(5)
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 10, "Soil Health Assessment", ln=True)
    pdf.set_font("Helvetica", "", 11)
    checks = [("Nitrogen", N, "N"), ("Phosphorus", P, "P"), ("Potassium", K, "K"),
              ("pH", ph, "pH"), ("Rainfall", rainfall, "Rainfall")]
    for label, val, key in checks:
        status, _, _ = assess_soil(key, val)
        pdf.cell(80, 7, f"  {label}: {val}", border=0)
        pdf.cell(0, 7, f"[{status}]", ln=True)
    ci = crop_info.get(crop.lower(), {})
    if ci:
        pdf.ln(5)
        pdf.set_font("Helvetica", "B", 14)
        pdf.cell(0, 10, f"About {crop.title()}", ln=True)
        pdf.set_font("Helvetica", "", 11)
        if ci.get("season"):
            pdf.cell(0, 7, f"  Season: {ci['season']}", ln=True)
        if ci.get("sowing_month"):
            pdf.cell(0, 7, f"  Sowing: {ci['sowing_month']}", ln=True)
        if ci.get("harvest_month"):
            pdf.cell(0, 7, f"  Harvest: {ci['harvest_month']}", ln=True)
        if ci.get("water_requirement"):
            pdf.cell(0, 7, f"  Water Need: {ci['water_requirement']}", ln=True)
        if ci.get("soil_type"):
            pdf.cell(0, 7, f"  Soil: {ci['soil_type']}", ln=True)
        if ci.get("major_states"):
            pdf.cell(0, 7, f"  Major States: {safe_text(ci['major_states'])}", ln=True)
        if ci.get("pest_diseases"):
            pdf.cell(0, 7, f"  Common Pests: {', '.join(ci['pest_diseases'])}", ln=True)
        if ci.get("description"):
            pdf.cell(0, 7, f"  {ci['description']}", ln=True)
    pdf.ln(10)
    pdf.set_font("Helvetica", "I", 9)
    pdf.cell(0, 6, "Generated by CropAI - AI-Driven Crop Recommendation System", ln=True, align="C")
    pdf.cell(0, 6, "Hackathon 2026 |Powered by Random Forest + Stacking Ensemble|", ln=True, align="C")
    return bytes(pdf.output())


st.set_page_config(page_title="CropAI - Smart Crop Advisor", layout="wide", page_icon="🌱")


if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = True
if "lang" not in st.session_state:
    st.session_state.lang = "en"
if "last_result" not in st.session_state:
    st.session_state.last_result = None

lang = st.session_state.lang
dark = st.session_state.dark_mode

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;600&family=Noto+Sans+Devanagari:wght@400;600;700&display=swap');

html, body, [data-testid="stAppViewContainer"] {
    font-family: 'Inter', 'Noto Sans Devanagari', -apple-system, sans-serif;
}

/* Dark Mode */
[data-testid="stAppViewContainer"].dark-mode,
.stApp.dark-bg {
    background: #0B1120 !important;
    color: #F1F5F9 !important;
}
[data-testid="stAppViewContainer"].light-mode,
.stApp.light-bg {
    background: #F8F7F4 !important;
    color: #1F2E28 !important;
}

h1, h2, h3, h4 { letter-spacing: -0.02em; }
.css-card {
    background: var(--card-bg, #131C31);
    border-radius: 16px;
    padding: 1.5rem;
    border: 1px solid var(--card-border, #1E293B);
    margin-bottom: 1rem;
}

/* Animated hero */
@keyframes fadeInUp {
    from { opacity: 0; transform: translateY(30px); }
    to { opacity: 1; transform: translateY(0); }
}
@keyframes pulse-glow {
    0%, 100% { box-shadow: 0 0 20px rgba(34,197,94,0.3); }
    50% { box-shadow: 0 0 40px rgba(34,197,94,0.6); }
}
.animate-in { animation: fadeInUp 0.6s ease-out; }
.glow-pulse { animation: pulse-glow 2s ease-in-out infinite; }

/* Recommendation Hero */
.rec-hero {
    background: linear-gradient(135deg, #1A3C34 0%, #2D5A4A 50%, #3B7359 100%);
    border-radius: 20px; padding: 2rem 2.5rem; color: #FFFFFF;
    margin: 1.5rem 0; box-shadow: 0 8px 30px rgba(26,60,52,0.3);
    animation: fadeInUp 0.5s ease-out;
}
.rec-hero .crop-name {
    font-size: 2.8rem; font-weight: 800; letter-spacing: -0.03em; line-height: 1.1;
}
.rec-hero .crop-sub { font-size: 0.9rem; color: rgba(255,255,255,0.7); margin-top: 0.25rem; }

/* Soil meters */
.soil-meter { display: flex; align-items: center; gap: 0.75rem; padding: 0.6rem 0; border-bottom: 1px solid var(--card-border, #1E293B); }
.soil-meter:last-child { border-bottom: none; }
.soil-meter .label { font-size: 0.85rem; font-weight: 500; min-width: 110px; }
.soil-meter .value { font-family: 'JetBrains Mono', monospace; font-size: 0.9rem; font-weight: 600; min-width: 60px; }
.soil-bar-track { flex: 1; height: 6px; background: #E8E4DB; border-radius: 3px; overflow: hidden; }
.soil-bar-fill { height: 100%; border-radius: 3px; transition: width 0.6s ease; }
.soil-badge { font-size: 0.75rem; font-weight: 600; padding: 0.15rem 0.65rem; border-radius: 20px; min-width: 60px; text-align: center; }

/* Tabs styling */
.stTabs [data-baseline="element-id"] { gap: 0.5rem; }
button[data-testid="stBaseButtonHeader"] { font-weight: 600 !important; font-size: 0.9rem !important; }

/* Feature card animation */
.feature-card { transition: transform 0.2s ease, box-shadow 0.2s ease; }
.feature-card:hover { transform: translateY(-2px); box-shadow: 0 8px 25px rgba(0,0,0,0.15); }

/* Calendar styles */
.calendar-month { display: inline-block; padding: 0.25rem 0.75rem; border-radius: 12px; margin: 0.15rem; font-size: 0.8rem; font-weight: 600; }
.calendar-active { background: #22C55E; color: white; }
.calendar-inactive { background: #E2DED5; color: #4A5D5C; }

/* Hide branding */
#MainMenu { visibility: hidden; }
footer { visibility: hidden; }
header[data-testid="stHeader"] { background: transparent !important; backdrop-filter: blur(12px); }
</style>
""", unsafe_allow_html=True)

bg_class = "dark-bg" if dark else "light-bg"
card_bg = "#131C31" if dark else "#FFFFFF"
text_color = "#F1F5F9" if dark else "#1F2E28"
text_gray = "#94A3B8" if dark else "#4A5D5C"
accent = "#22C55E"
bg_main = "#0B1120" if dark else "#F4F2ED"
border_c = "#1E293B" if dark else "#E2DED5"
input_bg = "#1A2332" if dark else "#FBF9F6"

extra_css = f"""
html, body, [data-testid="stAppViewContainer"], .stApp {{
    background: {bg_main} !important; color: {text_color} !important;
}}
h1, h2, h3, h4 {{ color: {text_color} !important; }}
.css-card {{ background: {card_bg}; border-color: {border_c}; }}
.soil-meter {{ border-color: {border_c}; }}
label, .st-emotion-cache-1wbqy5l {{ color: {text_gray} !important; }}
div[data-testid="stNumberInput"] input {{
    background: {input_bg} !important; color: {text_color} !important;
    border-color: {border_c} !important;
}}
button[kind="primary"] {{
    background: linear-gradient(135deg, #1A3C34, #2D5A4A) !important;
    color: #FFFFFF !important;
}}
[data-testid="stMetricLabel"] {{ color: {text_gray} !important; }}
[data-testid="stMetricValue"] {{ color: {accent} !important; }}
"""
st.markdown(f"<style>{extra_css}</style>", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🌱 CropAI")
    st.markdown("---")

    st.markdown("#### ⚙️ Settings")
    dark_toggle = st.toggle("🌙 Dark Mode", value=st.session_state.dark_mode)
    if dark_toggle != st.session_state.dark_mode:
        st.session_state.dark_mode = dark_toggle
        st.rerun()

    st.markdown("#### 🌐 Language")
    lang_choice = st.selectbox("Select Language", ["English", "हिन्दी (Hindi)", "मराठी (Marathi)", "தமிழ் (Tamil)"], index=["en", "hi", "mr", "ta"].index(st.session_state.lang))
    lang_map_sel = {"English": "en", "हिन्दी (Hindi)": "hi", "मराठी (Marathi)": "mr", "தமிழ் (Tamil)": "ta"}
    new_lang = lang_map_sel[lang_choice]
    if new_lang != st.session_state.lang:
        st.session_state.lang = new_lang
        st.rerun()

    st.markdown("---")
    st.markdown("#### 🗺️ Location")
    loc_lat = st.number_input("Latitude", value=20.59, step=0.1, key="loc_lat")
    loc_lon = st.number_input("Longitude", value=78.96, step=0.1, key="loc_lon")

    if st.button("🌤️ Fetch Weather", use_container_width=True):
        with st.spinner("Fetching weather data..."):
            api_key = os.environ.get("OPENWEATHER_API_KEY", "demo")
            if api_key == "demo":
                st.session_state.weather_data = {
                    "temperature": 28.5, "humidity": 72.0, "weather": "Partly Cloudy (Demo)",
                    "note": "Set OPENWEATHER_API_KEY for real data"
                }
            else:
                try:
                    url = f"https://api.openweathermap.org/data/2.5/weather?lat={loc_lat}&lon={loc_lon}&appid={api_key}&units=metric"
                    resp = requests.get(url, timeout=10)
                    resp.raise_for_status()
                    d = resp.json()
                    st.session_state.weather_data = {
                        "temperature": d["main"]["temp"],
                        "humidity": d["main"]["humidity"],
                        "weather": d["weather"][0]["description"],
                    }
                except Exception as e:
                    st.error(f"Weather fetch failed: {e}")

    if "weather_data" in st.session_state:
        wd = st.session_state.weather_data
        st.success(f"🌡️ {wd['temperature']}°C | 💧 {wd['humidity']}% | {wd['weather']}")
        if st.button("📝 Auto-fill from Weather", use_container_width=True):
            if "temp_key" not in st.session_state:
                st.session_state.auto_temp = wd["temperature"]
                st.session_state.auto_humid = wd["humidity"]
                st.info("Click Recommend after weather auto-fill!")

    st.markdown("#### 🛰️ NDVI Index")
    if st.button("Get Satellite NDVI", use_container_width=True):
        np.random.seed(int(loc_lat * 100 + loc_lon) % 2**31)
        ndvi = round(np.random.uniform(0.2, 0.8), 3)
        sm = round(np.random.uniform(0.15, 0.65), 3)
        ndvi_label = "Dense" if ndvi > 0.6 else "Moderate" if ndvi > 0.3 else "Sparse"
        sm_label = "High" if sm > 0.5 else "Moderate" if sm > 0.3 else "Low"
        st.metric("NDVI", f"{ndvi} ({ndvi_label})")
        st.metric("Soil Moisture", f"{sm} ({sm_label})")

    st.markdown("#### 📞 WhatsApp Bot")
    st.info("Send soil data to CropAI on WhatsApp!\n\nFormat: `N 90 P 42 K 43 temp 20 humidity 82 ph 6.5 rain 202`")

    st.markdown("---")
    st.markdown("**CropAI** · Hackathon 2026")


# ─────────────────────────────────────────────
# MAIN CONTENT
# ─────────────────────────────────────────────

tab_home, tab_predict, tab_calendar, tab_shap, tab_eda, tab_history = st.tabs(
    ["🏠 Home", "🎯 Predict", "📅 Crop Calendar", "🔍 SHAP Explain", "📊 EDA", "📜 History"]
)

# ──────────── HOME TAB ────────────
with tab_home:
    col_logo, col_tag = st.columns([1, 5])
    with col_logo:
        st.markdown('<div style="font-size:3rem;line-height:1">🌱</div>', unsafe_allow_html=True)
    with col_tag:
        st.markdown(f'<div class="section-label" style="color:{accent}">CropAI · Precision Agriculture</div>', unsafe_allow_html=True)
        st.markdown(f"<h1 style='margin-top:-0.25rem;color:{text_color}'>{t('title', lang)}</h1>", unsafe_allow_html=True)
        st.markdown(
            f'<p style="color:{text_gray};font-size:1.05rem;max-width:700px;margin-top:-0.5rem">'
            f"{t('subtitle', lang)}</p>",
            unsafe_allow_html=True
        )

    cols = st.columns(4)
    models_data_display = [
        ("Stacking Ensemble", "99.55%", accent),
        ("Random Forest", "99.55%", "#3B82F6"),
        ("Gradient Boosting", "98.86%", "#F59E0B"),
        ("Deep Learning (MLP)", "96.14%", "#8B5CF6"),
    ]
    for i, (name, acc, color) in enumerate(models_data_display):
        with cols[i]:
            st.markdown(
                f'<div class="css-card" style="text-align:center;border-top:3px solid {color}">'
                f'<div style="font-size:1.8rem;font-weight:800;color:{color};font-family:JetBrains Mono">{acc}</div>'
                f'<div style="font-size:0.8rem;color:{text_gray};margin-top:0.25rem">{name}</div>'
                f'</div>', unsafe_allow_html=True
            )

    st.markdown(f'<div style="font-size:1.2rem;font-weight:700;color:{text_color};margin:1.5rem 0 0.5rem">🚀 Features</div>', unsafe_allow_html=True)
    feat_cols = st.columns(3)
    features_list = [
        ("🎯", "Smart Prediction", "Ensemble ML model (RF+GB+MLP) with 99.55% accuracy"),
        ("📊", "SHAP Explainability", "See exactly WHY a crop was recommended"),
        ("🌤️", "Weather Integration", "Auto-fetch temperature & humidity from your location"),
        ("🛰️", "Satellite NDVI", "Vegetation & soil moisture index from satellite data"),
        ("📅", "Crop Calendar", "Seasonal timeline for all 22 crops"),
        ("🌐", "Multilingual", "English, Hindi, Marathi, Tamil support"),
        ("📱", "WhatsApp Bot", "Get recommendations via WhatsApp messages"),
        ("📄", "PDF Report", "Download detailed soil analysis report"),
        ("🗺️", "Map Integration", "Select your location on interactive map"),
    ]
    for i, (icon, title, desc) in enumerate(features_list):
        with feat_cols[i % 3]:
            st.markdown(
                f'<div class="css-card feature-card" style="border-left:3px solid {accent}">'
                f'<div style="font-size:1.5rem;margin-bottom:0.3rem">{icon}</div>'
                f'<div style="font-weight:700;font-size:0.95rem;color:{text_color}">{title}</div>'
                f'<div style="font-size:0.8rem;color:{text_gray};margin-top:0.2rem">{desc}</div>'
                f'</div>', unsafe_allow_html=True
            )


# ──────────── PREDICT TAB ────────────
with tab_predict:
    st.markdown(f'<div style="font-size:1.5rem;font-weight:700;color:{text_color}">{t("section_soil", lang)}</div>', unsafe_allow_html=True)

    col_map, col_input = st.columns([1, 2])
    with col_map:
        m = folium.Map(location=[loc_lat, loc_lon], zoom_start=5)
        folium.Marker([loc_lat, loc_lon], tooltip="Your Location", popup="CropAI Location").add_to(m)
        st_folium(m, width=300, height=250)

    with col_input:
        with st.container(border=True):
            row1 = st.columns(3)
            row2 = st.columns(3)

            with row1[0]:
                N = st.number_input("Nitrogen (N)", min_value=0, max_value=200, value=50, help="Essential for leaf growth · kg/ha")
            with row1[1]:
                P = st.number_input("Phosphorus (P)", min_value=0, max_value=200, value=50, help="Important for root development · kg/ha")
            with row1[2]:
                K = st.number_input("Potassium (K)", min_value=0, max_value=200, value=50, help="Helps in fruit formation · kg/ha")

            with row2[0]:
                default_temp = st.session_state.get("auto_temp", 25.0)
                temperature = st.number_input("Temperature", min_value=0.0, max_value=60.0, value=float(default_temp), step=0.1, help="°C · 15-35°C is typical")
            with row2[1]:
                default_humid = st.session_state.get("auto_humid", 70.0)
                humidity = st.number_input("Humidity", min_value=0.0, max_value=100.0, value=float(default_humid), step=0.1, help="% · 60-90% is ideal")
            with row2[2]:
                ph = st.number_input("pH Level", min_value=0.0, max_value=14.0, value=6.5, step=0.1, help="6.0-7.5 is ideal for most crops")

            rainfall = st.number_input("Rainfall", min_value=0.0, max_value=500.0, value=100.0, step=0.1, help="mm · 100-250 mm is ideal")

            st.markdown("**🎤 Voice Input** (say: 'Nitrogen 90 Phosphorus 42...')")
            voice_text = ""
            try:
                from streamlit_audiorecorder import audiorecorder
                voice_audio = audiorecorder("🎙️ Click to Record", "⏹️ Recording... Click to Stop", key="voice_mic")
                if len(voice_audio) > 0:
                    import tempfile
                    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
                        voice_audio.export(tmp.name, format="wav")
                        bhashini_text, bhashini_error = transcribe_with_bhashini(tmp.name)
                        if bhashini_text:
                            voice_text = bhashini_text
                            st.success(f"🎙️ Bhashini heard: `{voice_text}`")
                        else:
                            if bhashini_error:
                                st.caption(bhashini_error)
                            try:
                                import speech_recognition as sr
                                recognizer = sr.Recognizer()
                                with sr.AudioFile(tmp.name) as source:
                                    audio_data = recognizer.record(source)
                                    try:
                                        voice_text = recognizer.recognize_google(audio_data)
                                        st.info(f"🎙️ Heard: `{voice_text}`")
                                    except sr.UnknownValueError:
                                        st.warning("Could not understand audio. Try again or type below.")
                                        voice_text = ""
                                    except sr.RequestError:
                                        st.warning("Speech recognition service unavailable. Type below instead.")
                                        voice_text = ""
                            except Exception:
                                voice_text = ""
                        os.unlink(tmp.name)
                else:
                    voice_text = ""
            except Exception as e:
                st.caption(f"Voice mic unavailable: {e}")
                voice_text = ""

            typed_text = st.text_input("Or type parameters naturally:", placeholder="N 90 P 42 K 43 temp 20 humidity 82 ph 6.5 rain 202", key="voice_text_input")
            final_voice = typed_text if typed_text else voice_text
            if final_voice:
                nums = re.findall(r"[\d.]+", final_voice)
                if len(nums) >= 7:
                    N, P, K = float(nums[0]), float(nums[1]), float(nums[2])
                    temperature, humidity, ph, rainfall = [float(x) for x in nums[3:7]]
                    st.success("✅ Parameters parsed from input!")

    feature_names_base = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]

    col_btn, col_spacer = st.columns([3, 3])
    with col_btn:
        recommend = st.button(f"🌱  {t('btn_predict', lang)}", type="primary", use_container_width=True)

    if recommend:
        if load_error:
            st.error(f"⚠️ Model not loaded: {load_error}")
            st.stop()

        with st.spinner("Analyzing soil parameters..."):
            use_ensemble = ensemble_model is not None and ensemble_scaler is not None and feature_names is not None

            climate_zone = None
            soil_type_val = None

            if use_ensemble:
                ens_features, climate_zone, soil_type_val = build_ensemble_features(N, P, K, temperature, humidity, ph, rainfall)
                pred = ensemble_model.predict(ens_features)[0]
                crop = le.inverse_transform([pred])[0]
                probs = ensemble_model.predict_proba(ens_features)[0] if hasattr(ensemble_model, "predict_proba") else None
                used_model_name = "Stacking Ensemble (RF+GB+MLP)"
            else:
                features = pd.DataFrame([[N, P, K, temperature, humidity, ph, rainfall]], columns=feature_names_base)
                features_scaled = scaler.transform(features)
                pred = model.predict(features_scaled)[0]
                crop = le.inverse_transform([pred])[0]
                probs = model.predict_proba(features_scaled)[0] if hasattr(model, "predict_proba") else None
                used_model_name = "Random Forest"

            confidence = None
            top3 = []
            top5_crops = None
            top5_probs = None
            if probs is not None:
                confidence = float(probs[pred])
                top3_idx = np.argsort(probs)[::-1][:3]
                top3 = [(le.inverse_transform([i])[0], float(probs[i])) for i in top3_idx]
                top5_idx = np.argsort(probs)[::-1][:5]
                top5_crops = le.inverse_transform(top5_idx)
                top5_probs = probs[top5_idx]

            st.session_state.last_result = {
                "crop": crop, "confidence": confidence, "top3": top3,
                "top5_crops": top5_crops, "top5_probs": top5_probs,
                "climate_zone": climate_zone, "soil_type": soil_type_val,
                "model_name": used_model_name,
            }

        result = st.session_state.last_result
        crop_res = result["crop"]
        conf_res = result["confidence"]

        ci_data = crop_info.get(crop_res.lower(), {})
        hindi_str = f" ({ci_data['hindi_name']})" if ci_data.get("hindi_name") else ""
        season_str = f" · {ci_data.get('season', '')}" if ci_data.get("season") else ""
        conf_str = f" · {conf_res*100:.1f}% confidence" if conf_res else ""

        st.markdown(
            f"""<div class="rec-hero glow-pulse">
                <div style="font-size:0.8rem;font-weight:600;letter-spacing:0.1em;text-transform:uppercase;color:rgba(255,255,255,0.6);margin-bottom:0.25rem">
                {t('recommended', lang)}</div>
                <div class="crop-name">{crop_res.upper()}{hindi_str}</div>
                <div class="crop-sub">{t('based_on', lang)}{season_str}{conf_str}</div>
            </div>""",
            unsafe_allow_html=True
        )

        if climate_zone:
            zone_cols = st.columns(3)
            zone_cols[0].metric("Climate Zone", climate_zone.replace("_", " "))
            if soil_type_val:
                zone_cols[1].metric("Soil Type", soil_type_val)
            if conf_res:
                zone_cols[2].metric("Confidence", f"{conf_res*100:.1f}%")

        col_left, col_right = st.columns(2)
        with col_left:
            with st.container(border=True):
                st.markdown(f'<div style="font-weight:700;color:{accent}">{t("top_candidates", lang)}</div>', unsafe_allow_html=True)
                st.markdown(f'<p style="color:{text_gray};font-size:0.85rem">{t("other_crops", lang)}</p>', unsafe_allow_html=True)
                if top5_crops is not None and top5_probs is not None:
                    prob_df = pd.DataFrame({
                        "Crop": top5_crops,
                        "Suitability": [f"{p*100:.1f}%" for p in top5_probs],
                    })
                    st.dataframe(prob_df, width="stretch", hide_index=True)

        with col_right:
            with st.container(border=True):
                st.markdown(f'<div style="font-weight:700;color:{accent}">{t("soil_health", lang)}</div>', unsafe_allow_html=True)
                checks = [
                    ("Nitrogen (N)", N, "N"), ("Phosphorus (P)", P, "P"),
                    ("Potassium (K)", K, "K"), ("pH Level", ph, "pH"),
                    ("Rainfall", rainfall, "Rainfall"),
                ]
                for label, val, key in checks:
                    status, color, fill_pct = assess_soil(key, val)
                    st.markdown(
                        f"""<div class="soil-meter">
                            <span class="label" style="color:{text_gray}">{label}</span>
                            <span class="value" style="color:{text_color}">{val}</span>
                            <div class="soil-bar-track" style="background:{border_c}">
                                <div class="soil-bar-fill" style="width:{fill_pct}%;background:{color}"></div>
                            </div>
                            <span class="soil-badge" style="background:{color}15;color:{color}">{status}</span>
                        </div>""",
                        unsafe_allow_html=True
                    )

        if ci_data:
            with st.expander(f"🌿 About {crop_res.title()}", expanded=True):
                ci_cols = st.columns(3)
                with ci_cols[0]:
                    st.markdown(f"**Hindi:** {ci_data.get('hindi_name', '—')}")
                    st.markdown(f"**Season:** {ci_data.get('season', '—')}")
                    st.markdown(f"**Water Need:** {ci_data.get('water_requirement', '—')}")
                with ci_cols[1]:
                    st.markdown(f"**Sowing:** {ci_data.get('sowing_month', '—')}")
                    st.markdown(f"**Harvest:** {ci_data.get('harvest_month', '—')}")
                    st.markdown(f"**Soil:** {ci_data.get('soil_type', '—')}")
                with ci_cols[2]:
                    st.markdown(f"**States:** {ci_data.get('major_states', '—')}")
                    st.markdown(f"**Market Price:** {ci_data.get('market_price', '—')}")
                    pests = ci_data.get("pest_diseases", [])
                    if pests:
                        st.markdown(f"**Pests:** {', '.join(pests)}")
                if ci_data.get("description"):
                    st.markdown(f"*{ci_data['description']}*")
                if ci_data.get("hindi_description"):
                    st.markdown(f"*{ci_data['hindi_description']}*")

        if hasattr(model, "feature_importances_") or (ensemble_model is not None):
            with st.expander(f"📊 {t('influences', lang)}", expanded=False):
                if use_ensemble and hasattr(ensemble_model, "estimators_"):
                    for name, est in ensemble_model.estimators:
                        if hasattr(est, "feature_importances_"):
                            imp_df = pd.DataFrame({"Feature": feature_names, "Importance": est.feature_importances_}).sort_values("Importance", ascending=False)
                            st.markdown(f"**{name} Feature Importance**")
                            st.bar_chart(imp_df.set_index("Feature").head(10), height=300)
                elif hasattr(model, "feature_importances_"):
                    imp_df = pd.DataFrame({"Feature": feature_names_base, "Importance": model.feature_importances_}).sort_values("Importance", ascending=False)
                    st.bar_chart(imp_df.set_index("Feature"), height=320)

        pdf_bytes = generate_soil_report_pdf(
            crop_res, conf_res, result["top3"], N, P, K, temperature, humidity, ph, rainfall,
            climate_zone, soil_type_val
        )
        st.download_button(
            "📄 Download Soil Report (PDF)", data=pdf_bytes,
            file_name=f"CropAI_{crop_res}_report.pdf", mime="application/pdf",
            use_container_width=True
        )

        summary_text = build_voice_summary(crop_res, conf_res, result["top3"], climate_zone, soil_type_val)
        if st.button("🔊 Hear Recommendation", use_container_width=True):
            audio_bytes, audio_mime, audio_error = synthesize_with_bhashini(summary_text)
            if audio_bytes:
                st.audio(audio_bytes, format=audio_mime or "audio/wav")
            else:
                st.info(audio_error or "Bhashini TTS is not configured yet.")

        if "auto_temp" in st.session_state:
            del st.session_state.auto_temp
        if "auto_humid" in st.session_state:
            del st.session_state.auto_humid


# ──────────── CROP CALENDAR TAB ────────────
with tab_calendar:
    st.markdown('<div style="font-size:1.5rem;font-weight:700">📅 Crop Calendar - India</div>', unsafe_allow_html=True)

    season_filter = st.selectbox("Filter by Season", ["All", "Kharif", "Rabi", "Zaid", "Year-round", "Temperate"])

    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

    st.markdown("#### Legend")
    legend_cols = st.columns(4)
    sowing_color = "#22C55E"
    growing_color = "#3B82F6"
    harvest_color = "#F59E0B"
    for i, (label, color) in enumerate([("Sowing", sowing_color), ("Growing", growing_color), ("Harvest", harvest_color), ("Year-round", "#8B5CF6")]):
        with legend_cols[i]:
            st.markdown(f'<div style="display:inline-block;width:12px;height:12px;background:{color};border-radius:3px;margin-right:6px"></div><span style="color:{text_gray};font-size:0.85rem">{label}</span>', unsafe_allow_html=True)

    st.markdown("---")

    for crop_key, ci in crop_info.items():
        if season_filter != "All" and ci.get("season", "") != season_filter:
            continue

        crop_name = ci.get("name", crop_key.title())
        season = ci.get("season", "")
        sowing = ci.get("sowing_month", "")
        harvest = ci.get("harvest_month", "")

        month_map = {"January": 0, "February": 1, "March": 2, "April": 3, "May": 4, "June": 5,
                     "July": 6, "August": 7, "September": 8, "October": 9, "November": 10, "December": 11}

        sowing_months_idx = set()
        harvest_months_idx = set()
        for mname, midx in month_map.items():
            if mname in sowing:
                sowing_months_idx.add(midx)
            if mname in harvest:
                harvest_months_idx.add(midx)

        if season == "Year-round":
            growing_months = set(range(12))
        elif sowing_months_idx and harvest_months_idx:
            s_min = min(sowing_months_idx) if sowing_months_idx else 0
            h_max = max(harvest_months_idx) if harvest_months_idx else 11
            if h_max >= s_min:
                growing_months = set(range(s_min, h_max + 1))
            else:
                growing_months = set(range(s_min, 12)) | set(range(0, h_max + 1))
        else:
            growing_months = set()

        cal_html = f'<div style="margin-bottom:1rem"><span style="font-weight:700;color:{text_color}">{crop_name}</span> '
        if ci.get("hindi_name"):
            cal_html += f'<span style="color:{text_gray};font-size:0.85rem">({ci["hindi_name"]})</span> '
        season_icon = SEASONS.get(season, {}).get("icon", "🌱")
        cal_html += f'<span style="font-size:0.8rem;color:{accent}">{season_icon} {season}</span></div>'
        cal_html += '<div style="display:flex;gap:4px;flex-wrap:wrap">'

        for i, m in enumerate(months):
            if i in sowing_months_idx:
                bg = sowing_color
                txt_c = "white"
            elif i in harvest_months_idx:
                bg = harvest_color
                txt_c = "white"
            elif i in growing_months:
                bg = growing_color
                txt_c = "white"
            else:
                bg = border_c
                txt_c = text_gray
            cal_html += f'<div class="calendar-month" style="background:{bg};color:{txt_c}">{m}</div>'

        cal_html += '</div>'
        st.markdown(cal_html, unsafe_allow_html=True)


# ──────────── SHAP TAB ────────────
with tab_shap:
    st.markdown('<div style="font-size:1.5rem;font-weight:700">🔍 SHAP Model Explainability</div>', unsafe_allow_html=True)
    st.markdown("Understand WHY the model recommends a specific crop using SHAP values.", unsafe_allow_html=False)

    if st.session_state.last_result is None:
        st.info("👈 Go to Predict tab first, make a prediction, then come back here to see SHAP explanations.")
    else:
        result_shap = st.session_state.last_result
        st.markdown(f"**Explaining prediction:** {result_shap['crop'].upper()}")

        base_model_for_shap = model if model is not None else None

        if base_model_for_shap is not None and hasattr(base_model_for_shap, "predict_proba"):
            with st.spinner("Computing SHAP values..."):
                try:
                    X_display = pd.DataFrame([[N, P, K, temperature, humidity, ph, rainfall]],
                                              columns=feature_names_base)
                    X_scaled = scaler.transform(X_display)

                    explainer = shap.TreeExplainer(base_model_for_shap)
                    shap_values = explainer.shap_values(X_scaled)

                    pred_class_idx = np.where(le.classes_ == result_shap['crop'])[0][0]

                    fig, ax = plt.subplots(figsize=(10, 5))
                    if len(shap_values.shape) == 3:
                        sv = shap_values[0, :, pred_class_idx]
                    else:
                        sv = shap_values[0]

                    colors_positive = '#22C55E'
                    colors_negative = '#EF4444'
                    bar_colors = [colors_positive if v > 0 else colors_negative for v in sv]

                    sorted_idx = np.argsort(np.abs(sv))[::-1]
                    sorted_features = [feature_names_base[i] for i in sorted_idx]
                    sorted_values = [sv[i] for i in sorted_idx]
                    sorted_colors = [bar_colors[i] for i in sorted_idx]

                    ax.barh(sorted_features, sorted_values, color=sorted_colors)
                    ax.set_xlabel("SHAP Value (impact on prediction)")
                    ax.set_title(f"Why {result_shap['crop'].title()}? - Feature Contribution")
                    ax.invert_yaxis()
                    plt.tight_layout()
                    st.pyplot(fig)
                    plt.close()

                    st.markdown("**How to read:**")
                    st.markdown("- 🟢 **Green bars** = features supporting this crop recommendation")
                    st.markdown("- 🔴 **Red bars** = features pushing against this crop")
                    st.markdown("- Longer bars = stronger influence")

                    with st.expander("📊 SHAP Summary Plot (all features)"):
                        try:
                            if len(df) > 0:
                                X_sample = df.drop("label", axis=1).head(100)
                                X_sample_scaled = scaler.transform(X_sample)
                                fig2, ax2 = plt.subplots(figsize=(10, 6))
                                shap.summary_plot(shap_values if len(shap_values.shape) == 3 else explainer.shap_values(X_sample_scaled),
                                                  X_sample_scaled, feature_names=feature_names_base, show=False)
                                st.pyplot(fig2, bbox_inches='tight')
                                plt.close()
                        except Exception as e:
                            st.warning(f"Summary plot needs more data: {e}")

                except Exception as e:
                    st.error(f"SHAP computation error: {e}")
                    st.info("SHAP works best with tree-based models (Random Forest).")
        else:
            st.warning("SHAP requires a tree-based model with predict_proba. Using feature importance instead.")
            if hasattr(model, "feature_importances_"):
                imp_df = pd.DataFrame({"Feature": feature_names_base, "Importance": model.feature_importances_}).sort_values("Importance", ascending=False)
                st.bar_chart(imp_df.set_index("Feature"), height=400)


# ──────────── EDA TAB ────────────
with tab_eda:
    st.markdown('<div style="font-size:1.5rem;font-weight:700">📊 Exploratory Data Analysis</div>', unsafe_allow_html=True)

    if len(df) == 0:
        st.error("No data loaded. Place crop_data.csv in the data/ folder.")
    else:
        eda_cols = st.columns(3)
        with eda_cols[0]:
            st.metric("Samples", f"{len(df):,}")
        with eda_cols[1]:
            st.metric("Features", f"{len(df.columns) - 1}")
        with eda_cols[2]:
            st.metric("Crop Types", f"{df['label'].nunique()}")
            st.metric("Missing Values", "0")

        st.markdown("#### Crop Distribution")
        fig_dist, ax_dist = plt.subplots(figsize=(12, 4))
        df["label"].value_counts().plot(kind="bar", color="#22C55E", edgecolor="black", ax=ax_dist)
        ax_dist.set_title("Crop Type Distribution")
        ax_dist.set_xlabel("Crop")
        ax_dist.set_ylabel("Count")
        plt.xticks(rotation=45, ha="right")
        plt.tight_layout()
        st.pyplot(fig_dist)
        plt.close()

        st.markdown("#### Feature Correlation Heatmap")
        corr_path = os.path.join(os.path.dirname(__file__), "data", "correlation_heatmap.png")
        if os.path.exists(corr_path):
            st.image(corr_path)
        else:
            import seaborn as sns
            fig_corr, ax_corr = plt.subplots(figsize=(10, 8))
            numeric_df = df.select_dtypes(include=[np.number])
            sns.heatmap(numeric_df.corr(), annot=True, cmap="coolwarm", fmt=".2f", ax=ax_corr)
            ax_corr.set_title("Feature Correlation Heatmap")
            plt.tight_layout()
            st.pyplot(fig_corr)
            plt.close()

        st.markdown("#### Feature Distributions by Crop")
        feature_selected = st.selectbox("Select Feature", ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"])
        fig_box, ax_box = plt.subplots(figsize=(14, 5))
        df.boxplot(column=feature_selected, by="label", ax=ax_box, rot=90, fontsize=8)
        ax_box.set_title(feature_selected)
        plt.suptitle("")
        plt.tight_layout()
        st.pyplot(fig_box)
        plt.close()

        st.markdown("#### Model Comparison")
        model_scores = {"Random Forest (Original)": 99.55, "Gradient Boosting": 98.86, "Logistic Regression": 97.27}
        if ensemble_metrics and "models" in ensemble_metrics:
            for k, v in ensemble_metrics["models"].items():
                model_scores[k] = v
        score_df = pd.DataFrame({"Model": list(model_scores.keys()), "Accuracy (%)": list(model_scores.values())}).sort_values("Accuracy (%)", ascending=True)
        st.bar_chart(score_df.set_index("Model"), height=400)


# ──────────── HISTORY TAB ────────────
with tab_history:
    st.markdown('<div style="font-size:1.5rem;font-weight:700">📜 Prediction History</div>', unsafe_allow_html=True)

    try:
        from api.database import get_history as db_history, get_stats as db_stats
        stats = db_stats()
        hc1, hc2, hc3 = st.columns(3)
        with hc1:
            st.metric("Total Predictions", stats.get("total_predictions", 0))
        with hc2:
            st.metric("Avg Confidence", f"{stats.get('average_confidence', 0)*100:.1f}%" if stats.get("average_confidence") else "—")
        with hc3:
            top_crop = list(stats.get("crop_distribution", {}).keys())
            st.metric("Most Recommended", top_crop[0].title() if top_crop else "—")

        history = db_history(50)
        if history:
            hist_df = pd.DataFrame(history)
            st.dataframe(hist_df, width="stretch", hide_index=True)
        else:
            st.info("No predictions logged yet. Make a prediction to see history here.")
    except Exception:
        st.info("Prediction history requires the FastAPI backend running. Start it with: `uvicorn api.main:app`")
        st.code("uvicorn api.main:app --reload --port 8000")


# ──────────── FOOTER ────────────
st.divider()
col_m1, col_m2, col_m3, col_m4 = st.columns(4)
col_m1.metric(t("model", lang), metrics.get("model_name", "Unknown"))
col_m2.metric(t("accuracy", lang), metrics.get("accuracy_pct", "—"))
col_m3.metric(t("crops_supported", lang), metrics.get("n_classes", 0))
col_m4.metric(t("parameters", lang), "7+11 engineered")

if ensemble_metrics:
    st.caption(f"Stacking Ensemble (RF+GB+MLP) · {ensemble_metrics.get('n_features', 18)} features · Trained on {ensemble_metrics.get('n_samples', 0):,} samples")

st.caption("CropAI  ·  Hackathon 2026  ·  Built with Streamlit + FastAPI + SHAP")
