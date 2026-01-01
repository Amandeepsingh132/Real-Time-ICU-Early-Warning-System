import joblib
import pandas as pd

MODEL = joblib.load("icu_risk_model.joblib")

WINDOW = 10
VITALS = ["heart_rate", "spo2", "resp_rate"]

def build_features(df):
    for col in VITALS:
        df[f"{col}_mean"] = df[col].rolling(WINDOW).mean()
        df[f"{col}_std"] = df[col].rolling(WINDOW).std()
        df[f"{col}_delta"] = df[col].diff()
    return df.dropna().reset_index(drop=True)

def predict_risk(df):
    feats = df.drop(columns=["timestamp"])
    probs = MODEL.predict_proba(feats)[:, 1]
    return probs
