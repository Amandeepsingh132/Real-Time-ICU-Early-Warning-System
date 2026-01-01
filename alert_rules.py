THRESHOLDS = {
    "LOW":  0.45,  # replace with tuned values
    "MED":  0.65,
    "HIGH": 0.80
}

def risk_level(p):
    if p >= THRESHOLDS["HIGH"]:
        return "HIGH"
    if p >= THRESHOLDS["MED"]:
        return "MEDIUM"
    if p >= THRESHOLDS["LOW"]:
        return "LOW"
    return "NONE"
