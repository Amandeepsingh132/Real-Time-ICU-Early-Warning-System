import numpy as np
import pandas as pd

np.random.seed(42)

# -----------------------------
# CONFIG
# -----------------------------
N_STEPS = 600          # seconds (~10 min)
STABLE_PHASE = 300     # first 5 min stable

HR_RANGE = (50, 180)
SPO2_RANGE = (70, 100)
RR_RANGE = (8, 40)

# -----------------------------
# RISK LABEL FUNCTION
# -----------------------------
def compute_risk(hr, spo2, rr):
    abnormal = 0
    if spo2 < 92:
        abnormal += 1
    if hr > 110:
        abnormal += 1
    if rr > 25:
        abnormal += 1
    return 1 if abnormal >= 2 else 0


# -----------------------------
# MAIN GENERATOR
# -----------------------------
def generate_icu_timeseries(
    base_hr=76,
    base_spo2=97,
    base_rr=17,
    pulse=79,
    temperature=37.3,
    bp_sys=121,
    bp_dia=81,
    n_steps=N_STEPS
):
    rows = []

    hr = base_hr
    spo2 = base_spo2
    rr = base_rr

    for t in range(n_steps):

        # -------------------------
        # STABLE PHASE
        # -------------------------
        if t < STABLE_PHASE:
            hr += np.random.normal(0, 0.5)
            spo2 += np.random.normal(0, 0.2)
            rr += np.random.normal(0, 0.2)

        # -------------------------
        # DETERIORATION PHASE
        # -------------------------
        else:
            hr += np.random.normal(0.6, 0.4)
            spo2 -= np.random.normal(0.4, 0.3)
            rr += np.random.normal(0.3, 0.2)

        # -------------------------
        # CLIP TO PHYSIOLOGICAL LIMITS
        # -------------------------
        hr = np.clip(hr, *HR_RANGE)
        spo2 = np.clip(spo2, *SPO2_RANGE)
        rr = np.clip(rr, *RR_RANGE)

        risk = compute_risk(hr, spo2, rr)

        rows.append({
            "timestamp": t,
            "heart_rate": round(hr, 1),
            "spo2": round(spo2, 1),
            "resp_rate": round(rr, 1),
            "pulse": pulse,
            "temperature": temperature,
            "bp_sys": bp_sys,
            "bp_dia": bp_dia,
            "risk_label": risk
        })

    return pd.DataFrame(rows)


# -----------------------------
# RUN & SAVE
# -----------------------------
if __name__ == "__main__":
    df = generate_icu_timeseries()
    df.to_csv("synthetic_icu_data.csv", index=False)

    print("Saved synthetic_icu_data.csv")
    print(df["risk_label"].value_counts())
    print(df.describe())
