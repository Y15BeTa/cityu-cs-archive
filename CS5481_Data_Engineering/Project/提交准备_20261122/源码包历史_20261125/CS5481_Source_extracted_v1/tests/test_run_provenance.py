"""Offline tests for model and index identity recorded by real evaluation."""
import hashlib
import json
import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

from src.evaluate import _index_provenance, _load_real_runtime, _validate_model_identity
from src.validate_eval_set import DatasetError


class RunProvenanceTests(unittest.TestCase):
    config = {"generation": {"model": "deepseek-flash"}}

    def test_matching_model_is_accepted(self):
        with patch.dict(os.environ, {"LLM_MODEL": "deepseek-flash"}):
            self.assertEqual(_validate_model_identity(self.config, required=True), "deepseek-flash")
        with patch.dict(os.environ, {"LLM_MODEL": "deepseek-flash "}):
            with self.assertRaises(DatasetError):
                _validate_model_identity(self.config, required=True)

    def test_missing_model_allows_retrieval_only(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertIsNone(_validate_model_identity(self.config))

    def test_missing_model_blocks_generation(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(DatasetError):
                _validate_model_identity(self.config, required=True)

    def test_mismatch_fails_before_backend_and_generation(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "config.yaml"
            path.write_text("generation:\n  model: deepseek-flash\n", encoding="utf-8")
            with patch.dict(os.environ, {"LLM_MODEL": "other-model"}), \
                 patch("src.m2_adapter.create_backend") as backend, \
                 patch("src.generate.answer") as answer:
                with self.assertRaisesRegex(DatasetError, "differs"):
                    _load_real_runtime(path)
                backend.assert_not_called()
                answer.assert_not_called()

    def test_runtime_environment_change_blocks_generation(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "config.yaml"
            path.write_text("generation:\n  model: deepseek-flash\n", encoding="utf-8")
            with patch.dict(os.environ, {"LLM_MODEL": "deepseek-flash"}), \
                 patch("src.m2_adapter.create_backend"), \
                 patch("src.generate.answer") as answer:
                _, _, _, generate, _ = _load_real_runtime(path)
                os.environ["LLM_MODEL"] = "changed-model"
                with self.assertRaises(DatasetError):
                    generate("question", [{"text": "evidence"}])
                answer.assert_not_called()

    def test_records_actual_index_metadata_and_file_digest(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "index.sqlite3"
            path.write_bytes(b"frozen index bytes")
            metadata = {"config_fingerprint": "abc123", "source_sha1": "sourcehash",
                        "model_id": "actual-model", "source_file": "local-example-path"}
            index = SimpleNamespace(path=path, meta=lambda: metadata)
            backend = SimpleNamespace(store=SimpleNamespace(open=lambda strategy: index))
            recorded = _index_provenance(backend, ["A", "B"])
            self.assertEqual(recorded["A"]["config_fingerprint"], "abc123")
            self.assertEqual(recorded["B"]["model_id"], "actual-model")
            self.assertEqual(recorded["A"]["sqlite_sha256"], hashlib.sha256(path.read_bytes()).hexdigest())
            self.assertNotIn("source_file", recorded["A"])
            self.assertEqual(json.loads(json.dumps(recorded)), recorded)

    def test_protocol_backend_without_store_is_explicitly_unavailable(self):
        recorded = _index_provenance(SimpleNamespace(), ["A"])
        self.assertEqual(recorded, {"A": {"status": "unavailable"}})

    def test_mock_backend_metadata_is_not_misreported(self):
        self.assertEqual(_index_provenance(Mock(), ["B"])["B"]["status"], "unavailable")


if __name__ == "__main__":
    unittest.main()
