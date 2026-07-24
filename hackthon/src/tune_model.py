import pandas as pd
import numpy as np
import os
import json
import joblib
from datetime import datetime, timezone
from sklearn.model_selection import train_test_split, GridSearchCV, cross_val_score
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report

DATA_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "crop_data.csv")
MODEL_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "models")


def main():
    """Run hyperparameter tuning for the Random Forest model."""
    os.makedirs(MODEL_DIR, exist_ok=True)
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

    print("=== Cross-Validation: Default Random Forest ===")
    rf_default = RandomForestClassifier(random_state=42)
    cv_scores = cross_val_score(rf_default, X_train_scaled, y_train, cv=5, scoring='accuracy')
    print(f"CV Accuracy: {cv_scores.mean():.4f} (+/- {cv_scores.std():.4f})")

    print("\n=== Grid Search: Random Forest ===")
    param_grid = {
        'n_estimators': [100, 200, 300],
        'max_depth': [None, 20, 30],
        'min_samples_split': [2, 5],
    }

    rf = RandomForestClassifier(random_state=42)
    rf_search = GridSearchCV(rf, param_grid, cv=5, scoring='accuracy', n_jobs=-1, verbose=1)
    rf_search.fit(X_train_scaled, y_train)

    best_rf = rf_search.best_estimator_
    print(f"\nBest RF Params: {rf_search.best_params_}")
    print(f"Best CV Accuracy: {rf_search.best_score_:.4f}")

    y_pred_rf = best_rf.predict(X_test_scaled)
    test_acc_rf = accuracy_score(y_test, y_pred_rf)
    print(f"Test Accuracy: {test_acc_rf:.4f}")

    print("\n=== Final Model: Random Forest (Tuned) ===")
    print(classification_report(y_test, y_pred_rf, target_names=le.classes_))

    joblib.dump(best_rf, os.path.join(MODEL_DIR, "best_model.pkl"))
    joblib.dump(scaler, os.path.join(MODEL_DIR, "scaler.pkl"))
    joblib.dump(le, os.path.join(MODEL_DIR, "label_encoder.pkl"))
    print(f"\nTuned model saved to {MODEL_DIR}/")

    # Use the best CV score's std from grid search, not the default model's
    best_idx = rf_search.best_index_
    best_cv_std = rf_search.cv_results_['std_test_score'][best_idx]

    best_params_safe = {k: (v if v is not None else "None") for k, v in rf_search.best_params_.items()}
    metrics = {
        "model_name": type(best_rf).__name__,
        "accuracy": float(test_acc_rf),
        "accuracy_pct": f"{test_acc_rf * 100:.2f}%",
        "cv_accuracy": float(rf_search.best_score_),
        "cv_std": float(best_cv_std),
        "best_params": best_params_safe,
        "param_grid": param_grid,
        "n_samples": int(len(X_train) + len(X_test)),
        "n_features": int(X_train.shape[1]),
        "n_classes": int(len(le.classes_)),
        "classes": list(le.classes_),
        "default_cv_accuracy": float(cv_scores.mean()),
        "n_estimators": int(best_rf.n_estimators),
        "max_depth": best_rf.max_depth if best_rf.max_depth is not None else "None",
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "random_state": 42,
    }
    metrics_path = os.path.join(MODEL_DIR, "metrics.json")
    with open(metrics_path, "w") as f:
        json.dump(metrics, f, indent=2)
    print(f"Metrics saved to {metrics_path}")

    cv_results_path = os.path.join(MODEL_DIR, "cv_results.csv")
    pd.DataFrame(rf_search.cv_results_).to_csv(cv_results_path, index=False)
    print(f"CV results saved to {cv_results_path}")


if __name__ == "__main__":
    main()
