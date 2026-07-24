import pandas as pd
import numpy as np
import os
import json
import joblib
from datetime import datetime, timezone
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier, StackingClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "data", "crop_data.csv")
MODEL_DIR = os.path.join(BASE_DIR, "models")


def add_features(df):
    df = df.copy()
    df["N_P_ratio"] = df["N"] / (df["P"] + 1)
    df["N_K_ratio"] = df["N"] / (df["K"] + 1)
    df["P_K_ratio"] = df["P"] / (df["K"] + 1)
    df["NK_total"] = df["N"] + df["P"] + df["K"]

    def climate_zone(row):
        if row["temperature"] > 25 and row["humidity"] > 70:
            return "Tropical_Humid"
        elif row["temperature"] > 25:
            return "Tropical_Dry"
        elif 15 <= row["temperature"] <= 25:
            return "Temperate"
        else:
            return "Cool"

    def soil_type(ph):
        if ph < 5.5:
            return "Acidic"
        elif ph <= 7.5:
            return "Neutral"
        else:
            return "Alkaline"

    df["climate_zone"] = df.apply(climate_zone, axis=1)
    df["soil_type"] = df["ph"].apply(soil_type)
    df = pd.get_dummies(df, columns=["climate_zone", "soil_type"], drop_first=False)
    return df


def main():
    os.makedirs(MODEL_DIR, exist_ok=True)
    print("Loading data...")
    df_raw = pd.read_csv(DATA_PATH)
    df = add_features(df_raw)

    y = df["label"]
    X = df.drop("label", axis=1)

    le = LabelEncoder()
    y_encoded = le.fit_transform(y)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y_encoded, test_size=0.2, random_state=42, stratify=y_encoded
    )

    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    print(f"Training set: {X_train_scaled.shape[0]} samples, {X_train_scaled.shape[1]} features")
    print(f"Test set: {X_test_scaled.shape[0]} samples")

    results = {}

    print("\n=== Training MLP (Deep Learning) ===")
    mlp = MLPClassifier(
        hidden_layer_sizes=(128, 64, 32),
        activation="relu",
        solver="adam",
        max_iter=500,
        early_stopping=True,
        validation_fraction=0.1,
        random_state=42,
    )
    mlp.fit(X_train_scaled, y_train)
    mlp_acc = accuracy_score(y_test, mlp.predict(X_test_scaled))
    print(f"MLP Accuracy: {mlp_acc:.4f}")
    results["MLP"] = mlp_acc

    print("\n=== Training Ensemble Stacking ===")
    rf_base = RandomForestClassifier(n_estimators=300, random_state=42, n_jobs=-1)
    gb_base = GradientBoostingClassifier(n_estimators=100, random_state=42)
    mlp_base = MLPClassifier(hidden_layer_sizes=(128, 64, 32), max_iter=500, early_stopping=True, random_state=42)

    stacking = StackingClassifier(
        estimators=[
            ("rf", rf_base),
            ("gb", gb_base),
            ("mlp", mlp_base),
        ],
        final_estimator=LogisticRegression(max_iter=1000, random_state=42),
        cv=5,
        n_jobs=-1,
    )
    stacking.fit(X_train_scaled, y_train)
    stack_acc = accuracy_score(y_test, stacking.predict(X_test_scaled))
    print(f"Stacking Ensemble Accuracy: {stack_acc:.4f}")
    results["Stacking Ensemble"] = stack_acc

    print("\n=== Training Feature-Engineered Random Forest ===")
    rf_fe = RandomForestClassifier(n_estimators=300, random_state=42, n_jobs=-1)
    rf_fe.fit(X_train_scaled, y_train)
    rf_fe_acc = accuracy_score(y_test, rf_fe.predict(X_test_scaled))
    print(f"RF (Feature-Engineered) Accuracy: {rf_fe_acc:.4f}")
    results["RF_Feature_Engineered"] = rf_fe_acc

    print("\n=== Model Comparison ===")
    for name, acc in sorted(results.items(), key=lambda x: x[1], reverse=True):
        print(f"  {name}: {acc:.4f} ({acc*100:.2f}%)")

    best_name = max(results, key=results.get)
    best_acc = results[best_name]
    print(f"\nBest model: {best_name} with {best_acc*100:.2f}% accuracy")

    if stack_acc >= best_acc:
        best_name_save = "Stacking Ensemble"
    else:
        best_name_save = best_name

    joblib.dump(stacking, os.path.join(MODEL_DIR, "ensemble_model.pkl"))
    joblib.dump(rf_fe, os.path.join(MODEL_DIR, "rf_fe_model.pkl"))
    joblib.dump(mlp, os.path.join(MODEL_DIR, "mlp_model.pkl"))
    joblib.dump(scaler, os.path.join(MODEL_DIR, "ensemble_scaler.pkl"))
    joblib.dump(le, os.path.join(MODEL_DIR, "label_encoder.pkl"))

    feature_names = list(X.columns)
    joblib.dump(feature_names, os.path.join(MODEL_DIR, "feature_names.pkl"))

    engineered_feature_names = [f for f in feature_names if f not in ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]]
    ensemble_metrics = {
        "models": {k: round(v * 100, 2) for k, v in results.items()},
        "best_model": best_name_save,
        "best_accuracy_pct": f"{best_acc * 100:.2f}%",
        "best_accuracy": float(best_acc),
        "n_features": len(feature_names),
        "feature_names": feature_names,
        "engineered_features": engineered_feature_names,
        "base_features": ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"],
        "n_samples": len(df),
        "n_classes": len(le.classes_),
        "classes": list(le.classes_),
        "trained_at": datetime.now(timezone.utc).isoformat(),
    }

    with open(os.path.join(MODEL_DIR, "ensemble_metrics.json"), "w") as f:
        json.dump(ensemble_metrics, f, indent=2)

    print(f"\nAll models saved to {MODEL_DIR}/")
    print("Classification Report (Stacking Ensemble):")
    print(classification_report(y_test, stacking.predict(X_test_scaled), target_names=le.classes_))


if __name__ == "__main__":
    main()
