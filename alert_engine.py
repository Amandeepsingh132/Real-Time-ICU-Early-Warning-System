from collections import deque

THRESHOLDS = {
    "LOW": 0.45,
    "MED": 0.65,
    "HIGH": 0.80
}

class RiskSmoother:
    def __init__(self, window=5):
        self.buf = deque(maxlen=window)

    def smooth(self, p):
        self.buf.append(p)
        return sum(self.buf) / len(self.buf)

def risk_level(p):
    if p >= THRESHOLDS["HIGH"]:
        return "HIGH"
    if p >= THRESHOLDS["MED"]:
        return "MEDIUM"
    if p >= THRESHOLDS["LOW"]:
        return "LOW"
    return "NONE"


def rule_based_override(frame):
    """
    Immediate safety rules for extreme vitals.
    Fires even if ML model says 'stable'.
    """
    if frame.get("spo2") is not None and frame["spo2"] <= 75:
        return "HIGH", "Critical hypoxia (SpO2 ≤ 75%)"

    if frame.get("heart_rate") is not None and frame["heart_rate"] >= 140:
        return "HIGH", "Severe tachycardia (HR ≥ 140)"

    if frame.get("temperature") is not None and frame["temperature"] >= 40:
        return "HIGH", "Hyperthermia (Temp ≥ 40°C)"

    return None, None
