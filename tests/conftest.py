"""Shared pytest fixtures for AegisSight AI tests."""

import os

import numpy as np
import pytest

os.environ.setdefault("AEGIS_SKIP_MODEL_LOAD", "true")

# Legacy manual scripts (def main(), not pytest tests) — skip during collection.
collect_ignore = [
    "test_bytetrack.py",
    "test_dinov2.py",
    "test_engine.py",
    "test_install.py",
    "test_preprocess.py",
    "test_tracking_detector.py",
]


@pytest.fixture
def rng():
    return np.random.default_rng(seed=42)


@pytest.fixture
def random_embedding(rng):
    vec = rng.standard_normal(768).astype(np.float32)
    vec /= np.linalg.norm(vec)
    return vec


@pytest.fixture
def random_embeddings(rng):
    def _make(n=10):
        vecs = rng.standard_normal((n, 768)).astype(np.float32)
        norms = np.linalg.norm(vecs, axis=1, keepdims=True)
        return vecs / norms

    return _make


@pytest.fixture
def sample_bbox():
    from ai.core.models import BoundingBox

    return BoundingBox(x1=100, y1=200, x2=300, y2=400)


@pytest.fixture
def sample_detection(sample_bbox):
    from ai.core.models import Detection

    return Detection(
        bbox=sample_bbox,
        confidence=0.95,
        class_id=2,
        class_name="car",
        frame_id=1,
        track_id=1,
    )


@pytest.fixture
def sample_frame():
    return np.zeros((480, 640, 3), dtype=np.uint8)
