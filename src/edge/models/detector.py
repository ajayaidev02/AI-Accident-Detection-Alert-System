from typing import List, Tuple, Any
import numpy as np

try:
    from ultralytics import YOLO
except ImportError:  # pragma: no cover
    YOLO = None


Detection = Tuple[int, float, Tuple[int, int, int, int]]


class YoloDetector:
    def __init__(self, weights: str, conf: float = 0.35, iou: float = 0.45):
        self.conf = conf
        self.iou = iou
        self.model = YOLO(weights) if YOLO else None

    def detect(self, frame: np.ndarray) -> List[Detection]:
        if self.model is None:
            h, w = frame.shape[:2]
            box = (w // 3, h // 3, w // 3, h // 3)
            return [(2, 0.4, box)]  # vehicle class placeholder
        results = self.model.predict(frame, conf=self.conf, iou=self.iou, verbose=False)
        detections: List[Detection] = []
        for r in results:
            for box, cls, conf in zip(r.boxes.xyxy, r.boxes.cls, r.boxes.conf):
                x1, y1, x2, y2 = box.tolist()
                detections.append((int(cls), float(conf), (int(x1), int(y1), int(x2 - x1), int(y2 - y1))))
        return detections
