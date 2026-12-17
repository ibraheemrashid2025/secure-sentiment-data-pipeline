import unittest
import pandas as pd
from src.attacks import create_attacked_training


class AttackTests(unittest.TestCase):
    def test_all_attacks_are_manifested_and_sources_intact(self):
        train = pd.DataFrame({"record_id": [f"r{i}" for i in range(20)], "review_text": [f"text {i}" for i in range(20)], "training_label": [i % 2 for i in range(20)]})
        attacked, manifest = create_attacked_training(train, {"seed": 1, "attack_rate": .1})
        self.assertEqual(len(train), 20); self.assertEqual(set(manifest.attack_type), {"duplicate_spam", "near_duplicate", "label_manipulation"})
        self.assertTrue((attacked.iloc[:20].record_id == train.record_id).all())
