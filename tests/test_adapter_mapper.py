"""Tests for the AI adapter payload mapper."""

import pytest
from ai.core.models import BoundingBox, Detection
from integration.ai_adapter.mapper import build_detection_payload, severity_for_risk


class TestSeverityMapping:
    def test_critical(self):
        assert severity_for_risk(90) == "CRITICAL"

    def test_high(self):
        assert severity_for_risk(80) == "HIGH"

    def test_medium(self):
        assert severity_for_risk(50) == "MEDIUM"

    def test_low(self):
        assert severity_for_risk(10) == "LOW"


class TestBuildDetectionPayload:
    def test_valid_payload(self):
        dets = [
            Detection(
                bbox=BoundingBox(x1=10, y1=20, x2=100, y2=200),
                confidence=0.9,
                class_id=2,
                class_name="car",
                track_id=1,
            ),
            Detection(
                bbox=BoundingBox(x1=50, y1=60, x2=150, y2=250),
                confidence=0.85,
                class_id=5,
                class_name="bus",
                track_id=2,
            ),
        ]
        payload = build_detection_payload(
            source_id="CAM_01",
            event_type="VEHICLE_ANOMALY",
            risk_score=85,
            detections=dets,
        )
        assert payload["sourceId"] == "CAM_01"
        assert payload["eventType"] == "VEHICLE_ANOMALY"
        assert payload["riskScore"] == 85
        assert payload["vehicleCount"] == 2
        assert payload["severity"] == "HIGH"
        assert payload["confidence"] >= 0.0
        assert payload["confidence"] <= 1.0

    def test_empty_detections_returns_none(self):
        payload = build_detection_payload(
            source_id="CAM_01",
            event_type="VEHICLE_ANOMALY",
            risk_score=50,
            detections=[],
        )
        assert payload is None

    def test_requires_source_id(self):
        det = Detection(
            bbox=BoundingBox(x1=10, y1=20, x2=100, y2=200),
            confidence=0.9,
            class_id=2,
            class_name="car",
        )
        with pytest.raises(ValueError, match="source_id"):
            build_detection_payload(
                source_id="",
                event_type="VEHICLE_ANOMALY",
                risk_score=50,
                detections=[det],
            )
