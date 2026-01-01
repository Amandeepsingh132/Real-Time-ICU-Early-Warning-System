from collections import deque
import time

class RetrainTrigger:
    def __init__(
        self,
        drift_limit=3,
        alert_limit=5,
        window_size=50
    ):
        """
        This class DOES NOT retrain.
        It only decides if the model is READY to retrain.
        """
        self.data_drift_events = deque(maxlen=window_size)
        self.alert_events = deque(maxlen=window_size)

        self.drift_limit = drift_limit
        self.alert_limit = alert_limit

    def update(self, data_drift=False, alert=False):
        ts = int(time.time())

        if data_drift:
            self.data_drift_events.append(ts)

        if alert:
            self.alert_events.append(ts)

    def status(self):
        reasons = []

        if len(self.data_drift_events) >= self.drift_limit:
            reasons.append("persistent_data_drift")

        if len(self.alert_events) >= self.alert_limit:
            reasons.append("high_alert_frequency")

        if reasons:
            return {
                "ready": True,
                "reasons": reasons
            }

        return {
            "ready": False,
            "reasons": []
        }
