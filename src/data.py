"""IMDb loading, validation and persistent leak-resistant splits."""
from pathlib import Path
import json
import re
import pandas as pd
from sklearn.model_selection import train_test_split


def normalise_text(value):
    return re.sub(r"\s+", " ", str(value).strip()).lower()


def load_imdb(path, sample_size=0, seed=2026):
    frame = pd.read_csv(path)
    required = {"review", "sentiment"}
    if not required.issubset(frame.columns):
        raise ValueError(f"IMDb CSV must contain {required}; found {list(frame.columns)}")
    before = len(frame)
    frame = frame.dropna(subset=["review", "sentiment"]).copy()
    frame["review_text"] = frame.review.astype(str).str.strip()
    labels = frame.sentiment.astype(str).str.strip().str.lower().map({"negative": 0, "positive": 1})
    valid = frame.review_text.ne("") & labels.notna()
    invalid = int((~valid).sum())
    frame = frame.loc[valid, ["review_text"]].copy(); frame["training_label"] = labels[valid].astype(int)
    valid_before_dedup = len(frame)
    # Removing duplicate text before splitting avoids exact-text cross-split leakage.
    frame["text_key"] = frame.review_text.map(normalise_text)
    duplicates_removed = int(frame.duplicated("text_key").sum())
    frame = frame.drop_duplicates("text_key", keep="first").drop(columns="text_key")
    if sample_size and sample_size < len(frame):
        frame = frame.sample(n=sample_size, random_state=seed).sort_index()
    frame = frame.reset_index(drop=True)
    frame.insert(0, "record_id", [f"imdb_{i:06d}" for i in range(len(frame))])
    return frame, {"raw_rows": before, "valid_rows": len(frame), "missing_or_invalid_rows": before - valid_before_dedup,
                   "invalid_label_or_empty_rows": invalid, "duplicate_text_rows_removed": duplicates_removed,
                   "label_mapping": {"negative": 0, "positive": 1}}


def prepare_splits(config, root):
    raw, info = load_imdb(root / config["dataset_path"], config.get("sample_size", 0), config["seed"])
    train_val, test = train_test_split(raw, test_size=config["test_size"], stratify=raw.training_label, random_state=config["seed"])
    train, validation = train_test_split(train_val, test_size=config["validation_size"] / (1 - config["test_size"]),
                                         stratify=train_val.training_label, random_state=config["seed"] + 1)
    processed = root / "data" / "processed"; processed.mkdir(parents=True, exist_ok=True)
    for name, split in [("train", train), ("validation", validation), ("test", test)]:
        split.to_csv(processed / f"{name}.csv", index=False)
    (processed / "split_metadata.json").write_text(json.dumps({"config": config, "loading": info,
        "sizes": {"train": len(train), "validation": len(validation), "test": len(test)},
        "cross_split_exact_duplicate_policy": "normalize and remove before stratified split"}, indent=2), encoding="utf-8")
    return train.reset_index(drop=True), validation.reset_index(drop=True), test.reset_index(drop=True), info
