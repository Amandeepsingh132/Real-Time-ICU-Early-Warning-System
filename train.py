import pandas as pd
import numpy as np
import joblib

from xgboost import XGBClassifier
from sklearn.metrics import roc_auc_score, classification_report

# -----------------------------
# LOAD DATA
# -----------------------------
df = pd.read_csv("synthetic_icu_data.csv")

# -----------------------------
# FEATURE ENGINEERING
# -----------------------------
WINDOW = 10  # seconds

vitals = ["heart_rate", "spo2", "resp_rate"]

for col in vitals:
    df[f"{col}_mean"] = df[col].rolling(WINDOW).mean()
    df[f"{col}_std"] = df[col].rolling(WINDOW).std()
    df[f"{col}_delta"] = df[col].diff()

df = df.dropna().reset_index(drop=True)

# -----------------------------
# FEATURES / LABEL
# -----------------------------
X = df.drop(columns=["timestamp", "risk_label"])
y = df["risk_label"]

# -----------------------------
# 🔑 CORRECT SPLIT (KEY FIX)
# -----------------------------
# We explicitly build a test set that contains BOTH classes

stable_idx = df[df["risk_label"] == 0].index
risk_idx = df[df["risk_label"] == 1].index

# Take last part of stable + first part of deterioration
test_idx = list(stable_idx[-90:]) + list(risk_idx[:90])
train_idx = list(set(df.index) - set(test_idx))

X_train = X.loc[train_idx]
y_train = y.loc[train_idx]

X_test = X.loc[test_idx]
y_test = y.loc[test_idx]

print("Train label distribution:")
print(y_train.value_counts())
print("\nTest label distribution:")
print(y_test.value_counts())

# -----------------------------
# MODEL
# -----------------------------
model = XGBClassifier(
    n_estimators=200,
    max_depth=4,
    learning_rate=0.05,
    subsample=0.9,
    colsample_bytree=0.9,
    eval_metric="logloss",
    random_state=42
)

model.fit(X_train, y_train)

# -----------------------------
# EVALUATION
# -----------------------------
pred_probs = model.predict_proba(X_test)[:, 1]

auc = roc_auc_score(y_test, pred_probs)
print("\nAUC:", round(auc, 3))

print("\nClassification Report:")
print(classification_report(y_test, (pred_probs > 0.5).astype(int)))

# -----------------------------
# SAVE MODEL
# -----------------------------
joblib.dump(model, "icu_risk_model.joblib")
print("\nModel saved as icu_risk_model.joblib")
