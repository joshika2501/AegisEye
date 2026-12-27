"""Tests for cross-view matching and association."""

import numpy as np
from ai.core.models import FeatureRecord, MatchResult
from ai.crossview.association import AssociationEngine
from ai.crossview.matcher import CrossViewMatcher
from ai.crossview.temporal_filter import TemporalFilter
from ai.tracking.track_manager import VehicleTrack


class TestCrossViewMatcher:
    def test_confirmed_match(self):
        matcher = CrossViewMatcher(confirmed_threshold=0.92, probable_threshold=0.80)
        record = FeatureRecord(
            vehicle_id="car_1",
            camera_id="CCTV_01",
            timestamp=0,
            embedding=np.zeros(768, dtype=np.float32),
        )
        candidates = [MatchResult(record=record, score=0.95)]
        result = matcher.match(candidates)
        assert result["status"] == "CONFIRMED_MATCH"
        assert result["score"] == 0.95

    def test_probable_match(self):
        matcher = CrossViewMatcher()
        record = FeatureRecord(
            vehicle_id="car_1",
            camera_id="CCTV_01",
            timestamp=0,
            embedding=np.zeros(768, dtype=np.float32),
        )
        candidates = [MatchResult(record=record, score=0.85)]
        result = matcher.match(candidates)
        assert result["status"] == "PROBABLE_MATCH"

    def test_no_match(self):
        matcher = CrossViewMatcher()
        record = FeatureRecord(
            vehicle_id="car_1",
            camera_id="CCTV_01",
            timestamp=0,
            embedding=np.zeros(768, dtype=np.float32),
        )
        candidates = [MatchResult(record=record, score=0.5)]
        result = matcher.match(candidates)
        assert result["status"] == "NO_MATCH"

    def test_empty_candidates(self):
        matcher = CrossViewMatcher()
        result = matcher.match([])
        assert result["status"] == "NO_MATCH"
        assert result["best_match"] is None


class TestTemporalFilter:
    def test_valid_gap(self):
        tf = TemporalFilter(minimum_gap=0.5, maximum_gap=30.0)
        result = tf.validate(10.0, 15.0)
        assert result.valid is True
        assert result.time_gap == 5.0

    def test_too_quick(self):
        tf = TemporalFilter(minimum_gap=0.5, maximum_gap=30.0)
        result = tf.validate(10.0, 10.1)
        assert result.valid is False
        assert "too quickly" in result.reason

    def test_too_late(self):
        tf = TemporalFilter(minimum_gap=0.5, maximum_gap=30.0)
        result = tf.validate(10.0, 50.0)
        assert result.valid is False
        assert "too late" in result.reason

    def test_exact_minimum(self):
        tf = TemporalFilter(minimum_gap=0.5, maximum_gap=30.0)
        result = tf.validate(10.0, 10.5)
        assert result.valid is True

    def test_exact_maximum(self):
        tf = TemporalFilter(minimum_gap=0.5, maximum_gap=30.0)
        result = tf.validate(10.0, 40.0)
        assert result.valid is True


class TestAssociationEngine:
    def test_match_above_threshold(self):
        engine = AssociationEngine(similarity_threshold=0.92)
        source = VehicleTrack(track_id=1, class_name="car", confidence=0.9)
        target = VehicleTrack(track_id=2, class_name="car", confidence=0.85)
        result = engine.associate(source, target, similarity=0.95)
        assert result.matched is True
        assert result.confidence == 0.95

    def test_no_match_below_threshold(self):
        engine = AssociationEngine(similarity_threshold=0.92)
        source = VehicleTrack(track_id=1, class_name="car", confidence=0.9)
        target = VehicleTrack(track_id=2, class_name="car", confidence=0.85)
        result = engine.associate(source, target, similarity=0.7)
        assert result.matched is False
