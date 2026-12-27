"""
=========================================================
AegisSight AI Engine

Central AI pipeline orchestrator.

Pipeline:
  Frame → Detection (YOLO) → Tracking (ByteTrack) → Cropping
       → Embedding (DINOv2) → Cross-View Matching (FAISS)

Limitations:
  - Cross-camera Re-ID requires multiple camera streams
    with overlapping or adjacent fields of view.
  - Geolocation and drone route planning are not implemented.
  - GPU is recommended for real-time performance; CPU inference
    works but is significantly slower.
=========================================================
"""

from __future__ import annotations

import os
from dataclasses import asdict
from typing import Any, Dict, Optional

import numpy as np

from ai.core.models import Detection
from ai.detection.detector import VehicleDetector
from ai.detection.vehicle_crop import VehicleCropper
from ai.tracking.tracker import TrackingPipeline, TrackingResult
from ai.utils.logger import get_logger


class AegisSightEngine:
    """
    End-to-end AI engine for vehicle detection, tracking,
    and cross-camera re-identification.
    """

    def __init__(
        self,
        camera_id: str = "default",
        enable_embedding: bool = True,
        enable_crossview: bool = True,
    ):
        self.logger = get_logger("AegisSightEngine")
        self.logger.info("Initializing AegisSight AI Engine")

        skip_model = bool(os.getenv("AEGIS_SKIP_MODEL_LOAD"))
        self.detector: Optional[VehicleDetector] = None
        self.cropper = VehicleCropper()
        self.pipeline: Optional[TrackingPipeline] = None

        if not skip_model:
            self.detector = VehicleDetector()
            self.logger.info("Vehicle Detector loaded")

        self.pipeline = TrackingPipeline(
            camera_id=camera_id,
            enable_embedding=enable_embedding,
            enable_crossview=enable_crossview,
        )

        self.frame_count = 0
        self.logger.info("AegisSight AI Engine ready")

    def process(
        self,
        frame: np.ndarray,
        frame_id: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Process a single frame through the full pipeline.

        Returns a dict with detections, tracks, embeddings,
        matches, and metadata.
        """
        if frame is None or frame.size == 0:
            return self._empty_result()

        self.frame_count += 1
        fid = frame_id if frame_id is not None else self.frame_count

        if self.detector is None:
            return self._empty_result()

        detections = self.detector.track(frame, frame_id=fid, persist=True)
        crops = self.cropper.crop(frame, detections)

        result = self.pipeline.process(
            detections=detections,
            crops=crops,
            frame_id=fid,
        )

        return self._format_result(result, fid)

    def detect_only(
        self,
        frame: np.ndarray,
        frame_id: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Run detection without tracking or embedding."""
        if frame is None or frame.size == 0 or self.detector is None:
            return self._empty_result()

        self.frame_count += 1
        fid = frame_id if frame_id is not None else self.frame_count
        detections = self.detector.detect(frame, frame_id=fid)
        crops = self.cropper.crop(frame, detections)

        return {
            "frame_id": fid,
            "detections": [self._detection_dict(d) for d in detections],
            "num_detections": len(detections),
            "num_crops": len(crops),
            "crops": crops,
        }

    def _format_result(self, result: TrackingResult, frame_id: int) -> Dict[str, Any]:
        return {
            "frame_id": frame_id,
            "camera_id": result.camera_id,
            "timestamp": result.timestamp,
            "detections": [self._detection_dict(d) for d in result.detections],
            "tracked_detections": [self._detection_dict(d) for d in result.tracked_detections],
            "num_detections": len(result.detections),
            "num_tracked": len(result.tracked_detections),
            "num_embeddings": len(result.embeddings),
            "matches": result.matches,
            "active_tracks": result.active_tracks,
            "lost_tracks": result.lost_tracks,
        }

    @staticmethod
    def _detection_dict(d: Detection) -> Dict[str, Any]:
        return {
            "bbox": {"x1": d.bbox.x1, "y1": d.bbox.y1, "x2": d.bbox.x2, "y2": d.bbox.y2},
            "confidence": d.confidence,
            "class_name": d.class_name,
            "class_id": d.class_id,
            "track_id": d.track_id,
            "frame_id": d.frame_id,
        }

    @staticmethod
    def _empty_result() -> Dict[str, Any]:
        return {
            "frame_id": 0,
            "camera_id": "UNKNOWN",
            "timestamp": 0.0,
            "detections": [],
            "tracked_detections": [],
            "num_detections": 0,
            "num_tracked": 0,
            "num_embeddings": 0,
            "matches": [],
            "active_tracks": 0,
            "lost_tracks": 0,
        }
