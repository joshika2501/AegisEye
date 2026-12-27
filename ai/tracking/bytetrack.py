"""
=========================================================
AegisSight AI — ByteTrack Adapter

Wraps the Ultralytics built-in ByteTrack integration to provide
a consistent interface for the AegisSight tracking pipeline.

The previous placeholder (self.tracker = None, returning []) has been
replaced with an adapter that delegates to VehicleDetector.track(),
which uses the working Ultralytics ByteTrack implementation.
=========================================================
"""

from __future__ import annotations

from typing import List, Optional

import numpy as np

from ai.core.models import Detection
from ai.utils.logger import get_logger


class ByteTrackAdapter:
    """Adapter exposing Ultralytics ByteTrack results as a track-update interface."""

    def __init__(self):
        self.logger = get_logger("ByteTrackAdapter")
        self._active_track_ids: set[int] = set()
        self._lost_track_ids: set[int] = set()
        self._max_lost_age = 30
        self._lost_age: dict[int, int] = {}

    def update(self, detections: List[Detection]) -> List[Detection]:
        """Accept detections that already carry track_id from Ultralytics and manage track lifecycle."""
        current_ids: set[int] = set()
        tracked: List[Detection] = []

        for det in detections:
            if det.track_id is not None:
                current_ids.add(det.track_id)
                tracked.append(det)
                if det.track_id in self._lost_track_ids:
                    self._lost_track_ids.discard(det.track_id)
                    self._lost_age.pop(det.track_id, None)

        newly_lost = self._active_track_ids - current_ids
        for tid in newly_lost:
            self._lost_track_ids.add(tid)
            self._lost_age[tid] = 0

        expired = []
        for tid in self._lost_track_ids:
            self._lost_age[tid] = self._lost_age.get(tid, 0) + 1
            if self._lost_age[tid] > self._max_lost_age:
                expired.append(tid)
        for tid in expired:
            self._lost_track_ids.discard(tid)
            self._lost_age.pop(tid, None)

        self._active_track_ids = current_ids

        return tracked

    @property
    def active_count(self) -> int:
        return len(self._active_track_ids)

    @property
    def lost_count(self) -> int:
        return len(self._lost_track_ids)
