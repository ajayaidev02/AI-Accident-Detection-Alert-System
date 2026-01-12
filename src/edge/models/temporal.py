from collections import deque
from typing import Deque
import numpy as np


class TemporalModel:
    def __init__(self, window: int = 16):
        self.window = window
        self.buffer: Deque[float] = deque(maxlen=window)

    def add_observation(self, motion_energy: float, sensor_score: float):
        score = 0.6 * motion_energy + 0.4 * sensor_score
        self.buffer.append(score)

    def accident_probability(self) -> float:
        if not self.buffer:
            return 0.0
        arr = np.array(self.buffer)
        return float(np.tanh(arr.mean()))
