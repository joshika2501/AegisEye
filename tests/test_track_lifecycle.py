"""Tests for tracking lifecycle: ByteTrackAdapter + TrackManager."""

import numpy as np
import pytest

from ai.core.models import BoundingBox, Detection
from ai.tracking.bytetrack import ByteTrackAdapter
from ai.tracking.track_manager import TrackManager, VehicleTrack


def _make_detection(track_id, confidence=0.9, frame_id=1):
    return Detection(
        bbox=BoundingBox(x1=10, y1=20, x2=100, y2=200),
        confidence=confidence,
        class_id=2,
        class_name="car",
        frame_id=frame_id,
        track_id=track_id,
    )


class TestByteTrackAdapter:
    def test_update_returns_tracked_detections(self):
        adapter = ByteTrackAdapter()
        dets = [_make_detection(1), _make_detection(2)]
        result = adapter.update(dets)
        assert len(result) == 2
        assert adapter.active_count == 2
        assert adapter.lost_count == 0

    def test_lost_tracks_detected(self):
        adapter = ByteTrackAdapter()
        adapter.update([_make_detection(1), _make_detection(2)])
        adapter.update([_make_detection(1)])
        assert adapter.active_count == 1
        assert adapter.lost_count == 1

    def test_track_reappears(self):
        adapter = ByteTrackAdapter()
        adapter.update([_make_detection(1), _make_detection(2)])
        adapter.update([_make_detection(1)])
        assert adapter.lost_count == 1
        adapter.update([_make_detection(1), _make_detection(2)])
        assert adapter.lost_count == 0
        assert adapter.active_count == 2

    def test_expired_tracks_removed(self):
        adapter = ByteTrackAdapter()
        adapter._max_lost_age = 2
        adapter.update([_make_detection(1)])
        adapter.update([])  # lost age 1
        assert adapter.lost_count == 1
        adapter.update([])  # lost age 2
        assert adapter.lost_count == 1
        adapter.update([])  # lost age 3 → expired
        assert adapter.lost_count == 0

    def test_ignores_none_track_ids(self):
        adapter = ByteTrackAdapter()
        det = _make_detection(None)
        result = adapter.update([det])
        assert len(result) == 0
        assert adapter.active_count == 0


class TestTrackManager:
    def test_add_and_get(self):
        mgr = TrackManager()
        track = VehicleTrack(track_id=1, class_name="car", confidence=0.9)
        mgr.add_track(track)
        assert mgr.number_of_tracks() == 1
        assert mgr.get_track(1) is track

    def test_update_track(self):
        mgr = TrackManager()
        mgr.add_track(VehicleTrack(track_id=1, class_name="car", confidence=0.9))
        mgr.update_track(track_id=1, position=(50, 60), confidence=0.95, frame_id=2)
        track = mgr.get_track(1)
        assert track.confidence == 0.95
        assert track.last_frame == 2
        assert (50, 60) in track.history

    def test_remove_track(self):
        mgr = TrackManager()
        mgr.add_track(VehicleTrack(track_id=1, class_name="car", confidence=0.9))
        mgr.remove_track(1)
        assert mgr.number_of_tracks() == 0
        assert mgr.get_track(1) is None

    def test_clear(self):
        mgr = TrackManager()
        for i in range(5):
            mgr.add_track(VehicleTrack(track_id=i, class_name="car", confidence=0.9))
        mgr.clear()
        assert mgr.number_of_tracks() == 0

    def test_embedding_update(self, random_embedding):
        mgr = TrackManager()
        mgr.add_track(VehicleTrack(track_id=1, class_name="car", confidence=0.9))
        mgr.update_track(track_id=1, position=(0, 0), confidence=0.9, embedding=random_embedding)
        track = mgr.get_track(1)
        assert track.embedding is not None
        assert track.embedding.shape == (768,)
