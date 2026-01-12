from typing import Iterator
import logging
import os
import time
import numpy as np
import cv2

logger = logging.getLogger(__name__)


def stream_frames(uri: str, fallback_on_failure: bool = True) -> Iterator:
    cap = cv2.VideoCapture(uri)
    if not cap.isOpened():
        if not fallback_on_failure:
            raise RuntimeError(f"Cannot open stream {uri}")
        logger.warning("Cannot open stream %s; generating dummy frames for demo.", uri)
        while True:
            # Simple synthetic frame with moving bar to exercise the pipeline without a real stream.
            t = time.time()
            h, w = 480, 640
            frame = np.zeros((h, w, 3), dtype=np.uint8)
            bar_x = int((t * 50) % w)
            frame[:, bar_x : min(bar_x + 10, w), :] = 255
            yield frame
        return
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        yield frame
    cap.release()
