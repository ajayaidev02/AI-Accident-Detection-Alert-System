from typing import List, Tuple
import itertools

Detection = Tuple[int, float, Tuple[int, int, int, int]]


class Track:
    def __init__(self, track_id: int, detection: Detection):
        self.id = track_id
        self.detection = detection
        self.age = 0

    def update(self, detection: Detection):
        self.detection = detection
        self.age += 1


class DeepSortTracker:
    def __init__(self):
        self._counter = itertools.count(1)
        self.tracks: List[Track] = []

    def update(self, detections: List[Detection]) -> List[Track]:
        updated: List[Track] = []
        for det in detections:
            if self.tracks:
                track = self.tracks.pop(0)
                track.update(det)
            else:
                track = Track(next(self._counter), det)
            updated.append(track)
        self.tracks = updated
        return self.tracks
