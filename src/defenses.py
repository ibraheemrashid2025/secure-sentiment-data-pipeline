"""Explainable naive and hardened preprocessing with record-level audit data."""
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.neighbors import NearestNeighbors
from src.data import normalise_text

POSITIVE = {"excellent", "wonderful", "great", "good", "love", "loved", "best", "amazing", "enjoyed", "perfect"}
NEGATIVE = {"bad", "worst", "awful", "boring", "poor", "waste", "hate", "hated", "disappointing", "terrible"}


def _base_audit(data):
    audit = data.copy()
    for col in ["schema_error", "empty_text", "invalid_label", "exact_duplicate", "near_duplicate", "outlier", "label_alignment"]: audit[col] = False
    audit["near_similarity"] = 0.0; audit["length_z"] = 0.0; audit["alignment_score"] = 0
    audit["reason_codes"] = ""; audit["disposition"] = "accepted"
    return audit


def _append_reason(audit, mask, reason):
    audit.loc[mask, "reason_codes"] = audit.loc[mask, "reason_codes"].map(lambda x: reason if not x else x + ";" + reason)


def preprocess(data, config, pipeline="naive", disabled=None):
    """Return accepted records and an audit. Quarantined records are not trained on."""
    disabled = set(disabled or [])
    audit = _base_audit(data)
    required = {"record_id", "review_text", "training_label"}
    schema_bad = not required.issubset(audit.columns)
    if schema_bad:
        raise ValueError("Input data is missing required columns: " + ", ".join(sorted(required - set(audit.columns))))
    text = audit.review_text.astype(str); empty = audit.review_text.isna() | text.str.strip().eq("")
    invalid = ~audit.training_label.isin([0, 1])
    keys = text.map(normalise_text); dup = keys.duplicated(keep="first")
    for name, mask, reason in [("empty_text", empty, "empty_text"), ("invalid_label", invalid, "invalid_label"), ("exact_duplicate", dup, "exact_duplicate")]:
        audit.loc[mask, name] = True; _append_reason(audit, mask, reason)
    rejected = empty | invalid | dup
    if pipeline == "hardened":
        usable = ~rejected
        idx = audit.index[usable]; limit = int(config.get("near_duplicate_max_records", 5000))
        candidate = idx[:limit]
        if "near_duplicate" not in disabled and len(candidate) > 1:
            matrix = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), min_df=1).fit_transform(text.loc[candidate])
            distances, _ = NearestNeighbors(n_neighbors=2, metric="cosine", algorithm="brute").fit(matrix).kneighbors(matrix)
            similarities = 1 - distances[:, 1]
            audit.loc[candidate, "near_similarity"] = similarities
            near = similarities >= float(config["near_duplicate_threshold"])
            audit.loc[candidate[near], "near_duplicate"] = True; _append_reason(audit, candidate[near], "near_duplicate")
        lengths = text.loc[idx].str.split().str.len().astype(float); median = lengths.median(); mad = (lengths - median).abs().median() or 1.0
        z = 0.6745 * (lengths - median).abs() / mad; audit.loc[idx, "length_z"] = z
        if "outlier" not in disabled:
            out = z > float(config["outlier_z_threshold"]); audit.loc[idx[out], "outlier"] = True; _append_reason(audit, idx[out], "length_outlier")
        if "label_alignment" not in disabled:
            scores = text.loc[idx].str.lower().map(lambda v: len(set(v.replace(".", " ").split()) & POSITIVE) - len(set(v.replace(".", " ").split()) & NEGATIVE))
            audit.loc[idx, "alignment_score"] = scores
            align = ((audit.loc[idx, "training_label"] == 0) & (scores >= config["label_alignment_min_tokens"])) | ((audit.loc[idx, "training_label"] == 1) & (scores <= -config["label_alignment_min_tokens"]))
            audit.loc[idx[align], "label_alignment"] = True; _append_reason(audit, idx[align], "label_text_disagreement")
        suspicious = audit.near_duplicate | audit.outlier | audit.label_alignment
        audit.loc[suspicious & ~rejected, "disposition"] = "quarantined"
    audit.loc[rejected, "disposition"] = "rejected"
    return audit.loc[audit.disposition.eq("accepted"), data.columns].copy(), audit
