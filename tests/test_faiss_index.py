"""Tests for FAISS index operations."""

import time
import numpy as np
import pytest

from ai.core.models import FeatureRecord
from ai.crossview.faiss_index import FAISSIndex


def _make_record(vehicle_id, embedding):
    return FeatureRecord(
        vehicle_id=vehicle_id,
        camera_id="CCTV_01",
        timestamp=time.time(),
        embedding=embedding,
    )


class TestFAISSIndex:
    def test_add_and_size(self, random_embedding):
        index = FAISSIndex()
        record = _make_record("car_1", random_embedding)
        index.add(record)
        assert index.size() == 1

    def test_search_returns_results(self, random_embeddings):
        index = FAISSIndex()
        embeddings = random_embeddings(5)
        for i, emb in enumerate(embeddings):
            index.add(_make_record(f"car_{i}", emb))

        results = index.search(embeddings[0], k=3)
        assert len(results) == 3
        assert results[0].score >= results[1].score

    def test_self_match_score_near_one(self, random_embedding):
        index = FAISSIndex()
        index.add(_make_record("car_1", random_embedding))
        results = index.search(random_embedding, k=1)
        assert len(results) == 1
        assert results[0].score > 0.99

    def test_search_empty_index(self, random_embedding):
        index = FAISSIndex()
        results = index.search(random_embedding, k=5)
        assert results == []

    def test_clear(self, random_embeddings):
        index = FAISSIndex()
        for i, emb in enumerate(random_embeddings(10)):
            index.add(_make_record(f"car_{i}", emb))
        assert index.size() == 10
        index.clear()
        assert index.size() == 0

    def test_dimension_mismatch_rejected(self):
        index = FAISSIndex(dimension=768)
        bad_embedding = np.random.rand(512).astype(np.float32)
        record = _make_record("car_1", bad_embedding)
        with pytest.raises(ValueError, match="Expected embedding dimension"):
            index.add(record)

    def test_batch_add(self, random_embeddings):
        index = FAISSIndex()
        records = [_make_record(f"car_{i}", emb) for i, emb in enumerate(random_embeddings(20))]
        index.add_batch(records)
        assert index.size() == 20
