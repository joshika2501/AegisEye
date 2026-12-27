"""
=========================================================
AegisSight AI — Tracking Pipeline

Connects detection → tracking → embedding → cross-view matching.

Relies on Ultralytics ByteTrack (via VehicleDetector.track()) for
per-frame tracking, and DINOv2 + FAISS for cross-camera association.
=========================================================
"""

from __future__ import annotations

import os
import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

import numpy as np
from ai.core.models import Detection, FeatureRecord, VehicleCrop
from ai.crossview.faiss_index import FAISSIndex
from ai.crossview.matcher import CrossViewMatcher
from ai.crossview.temporal_filter import TemporalFilter
from ai.tracking.bytetrack import ByteTrackAdapter
from ai.tracking.track_manager import TrackManager, VehicleTrack
from ai.utils.logger import get_logger


@dataclass
class TrackingResult:
    """Structured result for one frame processed through the tracking pipeline."""

    detections: List[Detection] = field(default_factory=list)
    tracked_detections: List[Detection] = field(default_factory=list)
    crops: List[VehicleCrop] = field(default_factory=list)
    embeddings: List[np.ndarray] = field(default_factory=list)
    matches: List[Dict[str, Any]] = field(default_factory=list)
    active_tracks: int = 0
    lost_tracks: int = 0
    timestamp: float = 0.0
    camera_id: str = "UNKNOWN"


class TrackingPipeline:
    """
    End-to-end tracking pipeline for AegisSight.

    Stages:
    1. Accept detections with track IDs (from Ultralytics ByteTrack)
    2. Manage track lifecycle (active / lost / expired)
    3. Extract DINOv2 embeddings from vehicle crops
    4. Search FAISS index for cross-camera matches
    5. Apply temporal and similarity constraints
    """

    def __init__(
        self,
        camera_id: str = "UNKNOWN",
        enable_embedding: bool = True,
        enable_crossview: bool = True,
    ):
        self.logger = get_logger("TrackingPipeline")
        self.camera_id = camera_id

        self.tracker = ByteTrackAdapter()
        self.track_manager = TrackManager()

        self._enable_embedding = enable_embedding and not os.getenv("AEGIS_SKIP_MODEL_LOAD")
        self._enable_crossview = enable_crossview and self._enable_embedding

        self.encoder = None
        self.faiss_index = None
        self.matcher = None
        self.temporal_filter = None

        if self._enable_embedding:
            try:
                from ai.embedding.feature_extractor import FeatureExtractor

                self.encoder = FeatureExtractor()
            except Exception as e:
                self.logger.warning(f"Embedding disabled: {e}")
                self._enable_embedding = False
                self._enable_crossview = False

        if self._enable_crossview:
            self.faiss_index = FAISSIndex()
            self.matcher = CrossViewMatcher()
            self.temporal_filter = TemporalFilter()

        self.logger.info(
            f"TrackingPipeline initialized (camera={camera_id}, "
            f"embedding={self._enable_embedding}, crossview={self._enable_crossview})"
        )

    def process(
        self,
        detections: List[Detection],
        crops: List[VehicleCrop],
        frame_id: Optional[int] = None,
    ) -> TrackingResult:
        """Process one frame of detections through the full pipeline."""
        timestamp = time.time()

        tracked = self.tracker.update(detections)

        for det in tracked:
            existing = self.track_manager.get_track(det.track_id)
            if existing is None:
                self.track_manager.add_track(
                    VehicleTrack(
                        track_id=det.track_id,
                        class_name=det.class_name,
                        confidence=det.confidence,
                        first_frame=frame_id or 0,
                        last_frame=frame_id or 0,
                        first_camera=self.camera_id,
                        last_camera=self.camera_id,
                        history=[det.bbox.center],
                    )
                )
            else:
                self.track_manager.update_track(
                    track_id=det.track_id,
                    position=det.bbox.center,
                    confidence=det.confidence,
                    camera=self.camera_id,
                    frame_id=frame_id or 0,
                )

        embeddings: List[np.ndarray] = []
        matches: List[Dict[str, Any]] = []

        if self._enable_embedding and crops:
            for crop in crops:
                try:
                    embedding = self.encoder.extract(crop.image)
                    embeddings.append(embedding)

                    if crop.detection.track_id is not None:
                        track = self.track_manager.get_track(crop.detection.track_id)
                        if track is not None:
                            track.embedding = embedding

                    if self._enable_crossview and self.faiss_index.size() > 0:
                        search_results = self.faiss_index.search(embedding, k=3)
                        match_result = self.matcher.match(search_results)
                        matches.append(match_result)

                    record = FeatureRecord(
                        vehicle_id=str(crop.detection.track_id or "unknown"),
                        camera_id=self.camera_id,
                        timestamp=timestamp,
                        embedding=embedding,
                        confidence=crop.detection.confidence,
                        frame_id=frame_id,
                        bbox=(
                            crop.detection.bbox.x1,
                            crop.detection.bbox.y1,
                            crop.detection.bbox.x2,
                            crop.detection.bbox.y2,
                        ),
                    )
                    if self._enable_crossview:
                        self.faiss_index.add(record)

                except Exception as e:
                    self.logger.warning(f"Embedding failed for crop: {e}")

        return TrackingResult(
            detections=detections,
            tracked_detections=tracked,
            crops=crops,
            embeddings=embeddings,
            matches=matches,
            active_tracks=self.tracker.active_count,
            lost_tracks=self.tracker.lost_count,
            timestamp=timestamp,
            camera_id=self.camera_id,
        )
