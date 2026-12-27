"""
=========================================================
AegisSight AI — Vehicle Re-Identification

Not implemented as a standalone module. Cross-camera Re-ID
is currently handled by the combination of:
  - DINOv2 embedding (ai/embedding/dinov2_encoder.py)
  - FAISS similarity search (ai/crossview/faiss_index.py)
  - CrossViewMatcher decision layer (ai/crossview/matcher.py)

A dedicated Re-ID module would add re-ranking, occlusion handling,
and learned vehicle-specific features beyond DINOv2 general embeddings.
=========================================================
"""
