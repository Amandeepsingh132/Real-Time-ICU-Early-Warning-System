from collections import deque

class RiskSmoother:
    def __init__(self, window=5):
        self.buf = deque(maxlen=window)

    def update(self, p):
        self.buf.append(p)
        return sum(self.buf) / len(self.buf)
