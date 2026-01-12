from typing import Optional
import numpy as np

try:
    import cv2
except ImportError:  # pragma: no cover
    cv2 = None


class FlowEstimator:
    def __init__(self):
        self.prev_gray: Optional[np.ndarray] = None

    def compute_energy(self, frame: np.ndarray) -> float:
        if cv2 is None:
            return 0.0
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        if self.prev_gray is None:
            self.prev_gray = gray
            return 0.0
        flow = cv2.calcOpticalFlowFarneback(
            self.prev_gray,
            gray,
            None,
            0.5,
            3,
            15,
            3,
            5,
            1.2,
            0,
        )
        self.prev_gray = gray
        mag, _ = cv2.cartToPolar(flow[..., 0], flow[..., 1])
        return float(np.mean(mag))
