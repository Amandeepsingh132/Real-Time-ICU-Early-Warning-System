import numpy as np
import pandas as pd

class DriftDetector:
    def __init__(self, reference_df, features, z_threshold=3.0):
        self.features = features
        self.z_threshold = z_threshold

        self.ref_stats = {
            f: {
                "mean": reference_df[f].mean(),
                "std": reference_df[f].std()
            }
            for f in features
        }

    def detect(self, live_df):
        drift_report = []

        for f in self.features:
            ref_mean = self.ref_stats[f]["mean"]
            ref_std = self.ref_stats[f]["std"]

            live_mean = live_df[f].mean()

            if ref_std == 0:
                continue

            z_score = abs(live_mean - ref_mean) / ref_std

            if z_score > self.z_threshold:
                drift_report.append({
                    "feature": f,
                    "z_score": round(z_score, 2),
                    "status": "drift_detected"
                })

        return drift_report
    def frame_drift_score(self, frame):
        scores = {}

        for f in self.features:
            ref_mean = self.ref_stats[f]["mean"]
            ref_std = self.ref_stats[f]["std"]

            if ref_std == 0 or frame[f] is None:
                continue

            z = abs(frame[f] - ref_mean) / ref_std
            scores[f] = round(z, 2)

        return scores


    