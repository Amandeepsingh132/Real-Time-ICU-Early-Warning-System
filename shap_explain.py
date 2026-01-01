import pandas as pd
import joblib
import shap
import numpy as np

# -----------------------------
# LOAD MODEL + DATA
# -----------------------------
model = joblib.load("icu_risk_model.joblib")
df = pd.read_csv("synthetic_icu_data.csv")

# -----------------------------
# RECREATE FEATURES (MUST MATCH TRAINING)
# -----------------------------
WINDOW = 10
for col in ["heart_rate", "spo2", "resp_rate"]:
    df[f"{col}_mean"] = df[col].rolling(WINDOW).mean()
    df[f"{col}_std"] = df[col].rolling(WINDOW).std()
    df[f"{col}_delta"] = df[col].diff()

df = df.dropna().reset_index(drop=True)

X = df.drop(columns=["timestamp", "risk_label"])

# -----------------------------
# SHAP EXPLAINER
# -----------------------------
explainer = shap.TreeExplainer(model)
shap_values = explainer.shap_values(X)

# -----------------------------
# EXPLAIN A SINGLE FRAME
# -----------------------------
def explain_frame(idx, top_k=5):
    vals = shap_values[idx]
    feats = X.columns

    pairs = list(zip(feats, vals))
    pairs.sort(key=lambda x: abs(x[1]), reverse=True)

    explanation = [
        {
            "feature": f,
            "impact": round(float(v), 4),
            "direction": "increases risk" if v > 0 else "decreases risk"
        }
        for f, v in pairs[:top_k]
    ]
    return explanation

# Example usage
if __name__ == "__main__":
    idx = -1  # latest frame
    print(explain_frame(idx))
