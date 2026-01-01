import numpy as np
import pandas as pd
import joblib
from sklearn.metrics import precision_recall_curve

# Load data & model
df = pd.read_csv("synthetic_icu_data.csv")
model = joblib.load("icu_risk_model.joblib")

# Recreate features (same as training)
WINDOW = 10
for col in ["heart_rate", "spo2", "resp_rate"]:
    df[f"{col}_mean"] = df[col].rolling(WINDOW).mean()
    df[f"{col}_std"] = df[col].rolling(WINDOW).std()
    df[f"{col}_delta"] = df[col].diff()
df = df.dropna().reset_index(drop=True)

X = df.drop(columns=["timestamp", "risk_label"])
y = df["risk_label"]

probs = model.predict_proba(X)[:, 1]

precision, recall, thresholds = precision_recall_curve(y, probs)

# Pick thresholds by recall targets
def pick_threshold(target_recall):
    idx = np.where(recall >= target_recall)[0]
    return thresholds[idx[0]] if len(idx) else thresholds[-1]

TH_LOW = pick_threshold(0.60)   # early signal
TH_MED = pick_threshold(0.80)   # strong signal
TH_HIGH = pick_threshold(0.90)  # critical

print("Thresholds:")
print("LOW :", round(TH_LOW, 3))
print("MED :", round(TH_MED, 3))
print("HIGH:", round(TH_HIGH, 3))
