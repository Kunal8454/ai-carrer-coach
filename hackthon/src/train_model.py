import pandas as pd
import numpy as np
import os
import json
import joblib
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timezone
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

DATA_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "crop_data.csv")
MODEL_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "models")
os.makedirs(MODEL_DIR, exist_ok=True)

def load_and_preprocess():
    df = pd.read_csv(DATA_PATH)
    X = df.drop("label", axis=1)
    y = df["label"]
    le = LabelEncoder()
    y_encoded = le.fit_transform(y)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y_encoded, test_size=0.2, random_state=42, stratify=y_encoded
    )
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    return X_train_scaled, X_test_scaled, y_train, y_test, scaler, le

def train_and_evaluate(X_train, X_test, y_train, y_test, scaler, le):
    models = {
        "Random Forest": RandomForestClassifier(n_estimators=100, random_state=42),
        "Logistic Regression": LogisticRegression(max_iter=1000, random_state=42),
        "Gradient Boosting": GradientBoostingClassifier(n_estimators=100, random_state=42),
    }
    results = {}
    best_model = None
    best_acc = 0

    for name, model in models.items():
        print(f"\n=== Training {name} ===")
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)
        acc = accuracy_score(y_test, y_pred)
        results[name] = acc
        print(f"Accuracy: {acc:.4f}")
        print(classification_report(y_test, y_pred, target_names=le.classes_))

        cm = confusion_matrix(y_test, y_pred)
        plt.figure(figsize=(12, 10))
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
                    xticklabels=le.classes_, yticklabels=le.classes_)
        plt.title(f"{name} - Confusion Matrix")
        plt.ylabel('Actual')
        plt.xlabel('Predicted')
        plt.tight_layout()
        plt.savefig(os.path.join(MODEL_DIR, f"{name.replace(' ', '_').lower()}_cm.png"))
        plt.close()

        if acc > best_acc:
            best_acc = acc
            best_model = model

    print(f"\n===== Results =====")
    for name, acc in results.items():
        print(f"{name}: {acc:.4f}")
    print(f"\nBest Model: {type(best_model).__name__} with Accuracy: {best_acc:.4f}")

    joblib.dump(best_model, os.path.join(MODEL_DIR, "best_model.pkl"))
    joblib.dump(scaler, os.path.join(MODEL_DIR, "scaler.pkl"))
    joblib.dump(le, os.path.join(MODEL_DIR, "label_encoder.pkl"))
    print(f"\nModels saved to {MODEL_DIR}/")

    metrics = {
        "model_name": type(best_model).__name__,
        "accuracy": float(best_acc),
        "accuracy_pct": f"{best_acc * 100:.2f}%",
        "n_samples": int(len(X_train) + len(X_test)),
        "n_features": int(X_train.shape[1]),
        "n_classes": int(len(le.classes_)),
        "classes": list(le.classes_),
        "all_models": {name: float(acc) for name, acc in results.items()},
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "random_state": 42,
    }
    metrics_path = os.path.join(MODEL_DIR, "metrics.json")
    with open(metrics_path, "w") as f:
        json.dump(metrics, f, indent=2)
    print(f"Metrics saved to {metrics_path}")

    return best_model, results

if __name__ == "__main__":
    X_train, X_test, y_train, y_test, scaler, le = load_and_preprocess()
    print(f"Train: {X_train.shape}, Test: {X_test.shape}")
    best_model, results = train_and_evaluate(X_train, X_test, y_train, y_test, scaler, le)
