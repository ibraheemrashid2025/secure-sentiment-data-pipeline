import unittest
import pandas as pd
from src.defenses import preprocess
from src.evaluate import detection_metrics
from src.report import write_report


class EvaluationTests(unittest.TestCase):
    def test_dispositions_metrics_and_report(self):
        data = pd.DataFrame({"record_id": ["a", "b", "c"], "review_text": ["good film", "good film", ""], "training_label": [1, 1, 0], "is_attack": [False, True, False], "attack_type": ["benign", "duplicate_spam", "benign"]})
        accepted, audit = preprocess(data, {"near_duplicate_threshold": .8, "near_duplicate_max_records": 10, "outlier_z_threshold": 4, "label_alignment_min_tokens": 3}, "naive")
        self.assertEqual(len(accepted), 1); self.assertEqual(audit.disposition.value_counts()["rejected"], 2)
        metrics = detection_metrics(audit); self.assertEqual(metrics["detection_recall"], 1.0)
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as d:
            run_id, _ = write_report(Path(d), "attack", "naive", {"dataset_path": "x", "seed": 1}, audit)
            self.assertTrue((Path(d) / f"{run_id}_report.json").exists())

    def test_hardened_near_duplicate_quarantines(self):
        data = pd.DataFrame({"record_id": ["a", "b"], "review_text": ["this movie was very good", "this movie was very good indeed"], "training_label": [1, 1]})
        _, audit = preprocess(data, {"near_duplicate_threshold": .55, "near_duplicate_max_records": 10, "outlier_z_threshold": 99, "label_alignment_min_tokens": 99}, "hardened")
        self.assertTrue(audit.near_duplicate.any())
