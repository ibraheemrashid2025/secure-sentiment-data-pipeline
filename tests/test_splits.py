import tempfile
import unittest
from pathlib import Path
import pandas as pd
from src.data import load_imdb, prepare_splits


class SplitTests(unittest.TestCase):
    def test_loading_mapping_and_disjoint_splits(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d); (root / "data/raw").mkdir(parents=True)
            rows = [{"review": f"review {i}", "sentiment": "positive" if i % 2 else "negative"} for i in range(40)]
            rows += [{"review": " ", "sentiment": "positive"}, {"review": "review 0", "sentiment": "negative"}]
            pd.DataFrame(rows).to_csv(root / "data/raw/IMDB Dataset.csv", index=False)
            cfg = {"dataset_path": "data/raw/IMDB Dataset.csv", "sample_size": 0, "seed": 4, "test_size": .2, "validation_size": .1}
            train, val, test, info = prepare_splits(cfg, root)
            self.assertEqual(set(train.training_label), {0, 1}); self.assertFalse(set(train.record_id) & set(test.record_id))
            self.assertFalse(set(val.record_id) & set(test.record_id)); self.assertGreater(info["duplicate_text_rows_removed"], 0)
