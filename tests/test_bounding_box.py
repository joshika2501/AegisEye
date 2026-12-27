"""Tests for BoundingBox and Detection data models."""

from ai.core.models import BoundingBox, Detection


class TestBoundingBox:
    def test_dimensions(self):
        bbox = BoundingBox(x1=10, y1=20, x2=110, y2=120)
        assert bbox.width == 100
        assert bbox.height == 100

    def test_center(self):
        bbox = BoundingBox(x1=0, y1=0, x2=200, y2=100)
        assert bbox.center == (100, 50)

    def test_zero_size(self):
        bbox = BoundingBox(x1=50, y1=50, x2=50, y2=50)
        assert bbox.width == 0
        assert bbox.height == 0


class TestDetection:
    def test_creation(self, sample_bbox):
        det = Detection(
            bbox=sample_bbox,
            confidence=0.9,
            class_id=2,
            class_name="car",
        )
        assert det.confidence == 0.9
        assert det.class_name == "car"
        assert det.track_id is None
        assert det.frame_id is None

    def test_with_track_id(self, sample_bbox):
        det = Detection(
            bbox=sample_bbox,
            confidence=0.85,
            class_id=5,
            class_name="bus",
            track_id=42,
            frame_id=10,
        )
        assert det.track_id == 42
        assert det.frame_id == 10
