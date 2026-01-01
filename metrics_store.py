from collections import deque
import time

class MetricsStore:
    def __init__(self, max_points=300):
        self.data = deque(maxlen=max_points)

    def add(self, entry):
        self.data.append(entry)

    def get_all(self):
        return list(self.data)
