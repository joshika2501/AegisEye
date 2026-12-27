# AegisSight AI Pipeline

## Architecture

```
Video Frame
    │
    ▼
┌─────────────────────┐
│  VehicleDetector     │  YOLO11 inference, vehicle class filtering
│  (Ultralytics)       │  Outputs: Detection with BoundingBox, confidence
└─────────┬───────────┘
          │
          ▼
┌─────────────────────┐
│  ByteTrack           │  Ultralytics built-in tracker
│  (via model.track()) │  Assigns persistent track IDs per camera
└─────────┬───────────┘
          │
          ▼
┌─────────────────────┐
│  VehicleCropper      │  Extracts bounding box crops from frame
└─────────┬───────────┘
          │
          ▼
┌─────────────────────┐
│  DINOv2Encoder       │  facebook/dinov2-base, 768-dim L2-normalized
│  (HuggingFace)       │  embeddings for appearance matching
└─────────┬───────────┘
          │
          ▼
┌─────────────────────┐
│  FAISSIndex          │  IndexFlatIP (cosine via normalized vectors)
│  CrossViewMatcher    │  Confirmed ≥0.92, Probable ≥0.80, else NO_MATCH
│  TemporalFilter      │  Time gap: 0.5s–30s
└─────────┬───────────┘
          │
          ▼
     Structured Result
```

## Components

| Component | File | Status |
|-----------|------|--------|
| VehicleDetector | `ai/detection/detector.py` | Implemented |
| VehicleCropper | `ai/detection/vehicle_crop.py` | Implemented |
| ByteTrackAdapter | `ai/tracking/bytetrack.py` | Implemented (wraps Ultralytics) |
| TrackManager | `ai/tracking/track_manager.py` | Implemented |
| TrackingPipeline | `ai/tracking/tracker.py` | Implemented |
| AegisSightEngine | `ai/engine.py` | Implemented |
| DINOv2Encoder | `ai/embedding/dinov2_encoder.py` | Implemented |
| FeatureExtractor | `ai/embedding/feature_extractor.py` | Implemented |
| FAISSIndex | `ai/crossview/faiss_index.py` | Implemented |
| CrossViewMatcher | `ai/crossview/matcher.py` | Implemented |
| AssociationEngine | `ai/crossview/association.py` | Implemented |
| TemporalFilter | `ai/crossview/temporal_filter.py` | Implemented |
| CameraGraph | `ai/crossview/camera_graph.py` | Implemented (not populated) |
| TrackHistory | `ai/tracking/history.py` | Implemented |
| VehicleReID | `ai/reid/vehicle_reid.py` | Not implemented |
| GeoLocator | `ai/localization/geo_locator.py` | Not implemented |
| RoutePlanner | `ai/navigation/route_planner.py` | Not implemented |
| KalmanPredictor | `ai/tracking/kalman_predictor.py` | Not needed (ByteTrack has internal Kalman) |

## Running

```bash
# Full pipeline (requires YOLO model weights)
python -c "
from ai.engine import AegisSightEngine
import cv2
engine = AegisSightEngine(camera_id='CAM_01')
frame = cv2.imread('sample.jpg')
result = engine.process(frame)
print(result)
"

# Integration adapter (posts detections to backend)
SOURCE_ID=CAM_01 AI_EVENT_TYPE=VEHICLE_ANOMALY AI_RISK_SCORE=75 \
API_USERNAME=operator@aegissight.local API_PASSWORD='<your-operator-password>' \
python -m integration.ai_adapter.run_video
```

## Configuration

See `ai/configs/config.yaml` for model and threshold settings.

## Limitations

- Cross-camera Re-ID requires overlapping or adjacent camera fields of view
- DINOv2 produces general-purpose embeddings, not vehicle-specific features
- No geolocation (requires camera calibration parameters)
- No drone route planning (requires geolocation + flight constraints)
- GPU recommended for real-time performance; CPU inference is significantly slower
- FAISS index is in-memory; not persisted across restarts
