"""Authorized synthetic attacks: training data only, with evaluator provenance."""
import pandas as pd
import numpy as np


def _variant(text):
    return "  " + str(text).upper().replace(".", " . ") + "  "


def create_attacked_training(train, config):
    rng = np.random.default_rng(config["seed"] + 31); n = max(1, int(round(len(train) * config["attack_rate"])))
    selected = train.sample(n=min(n, len(train)), random_state=config["seed"] + 31)
    base = train.copy(); base["original_record_id"] = base.record_id; base["attack_type"] = "benign"; base["is_attack"] = False
    generated = []
    for attack_type in ["duplicate_spam", "near_duplicate", "label_manipulation"]:
        chosen = selected.sample(n=len(selected), random_state=int(rng.integers(1_000_000)))
        for copy_no, row in enumerate(chosen.itertuples(index=False)):
            copies = int(config.get("duplicate_copies", 2)) if attack_type == "duplicate_spam" else 1
            for repeat in range(copies):
                item = row._asdict().copy(); item["original_record_id"] = row.record_id; item["record_id"] = f"attack_{attack_type}_{copy_no:06d}_{repeat}"
                item["attack_type"] = attack_type; item["is_attack"] = True
                if attack_type == "duplicate_spam": item["review_text"] = row.review_text if repeat % 2 == 0 else _variant(row.review_text)
                elif attack_type == "near_duplicate": item["review_text"] = f"{row.review_text} Overall, this was my considered opinion."
                else: item["training_label"] = 1 - int(row.training_label)
                generated.append(item)
    attacked = pd.concat([base, pd.DataFrame(generated)], ignore_index=True)
    manifest = attacked.loc[attacked.is_attack, ["record_id", "original_record_id", "attack_type", "is_attack"]].copy()
    return attacked, manifest
