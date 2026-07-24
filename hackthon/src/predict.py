import joblib
import numpy as np
import os

MODEL_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "models")

_model = None
_scaler = None
_le = None


def _load_artifacts():
    """Lazily load model artifacts on first use."""
    global _model, _scaler, _le
    if _model is None:
        _model = joblib.load(os.path.join(MODEL_DIR, "best_model.pkl"))
        _scaler = joblib.load(os.path.join(MODEL_DIR, "scaler.pkl"))
        _le = joblib.load(os.path.join(MODEL_DIR, "label_encoder.pkl"))
    return _model, _scaler, _le


def predict_crop(N, P, K, temperature, humidity, ph, rainfall):
    """Predict the best crop for the given soil and environment parameters."""
    model, scaler, le = _load_artifacts()
    features = np.array([[N, P, K, temperature, humidity, ph, rainfall]])
    features_scaled = scaler.transform(features)
    pred = model.predict(features_scaled)
    crop = le.inverse_transform(pred)[0]
    return crop


if __name__ == "__main__":
    result = predict_crop(90, 42, 43, 20.88, 82.0, 6.5, 202.94)
    print(f"Predicted crop: {result}")
    print("\nTry your own prediction by calling predict_crop(N, P, K, temp, humidity, ph, rainfall)")
