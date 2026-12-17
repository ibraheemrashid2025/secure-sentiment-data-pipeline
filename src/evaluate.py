"""Model and provenance-based data-quality metrics."""
from sklearn.metrics import accuracy_score, classification_report, precision_recall_fscore_support


def classification_metrics(y_true, y_pred):
    p, r, f1, _ = precision_recall_fscore_support(y_true, y_pred, average="macro", zero_division=0)
    return {"accuracy": float(accuracy_score(y_true, y_pred)), "macro_precision": float(p),
            "macro_recall": float(r), "macro_f1": float(f1),
            "classification_report": classification_report(y_true, y_pred, labels=[0, 1],
                                                               target_names=["negative", "positive"],
                                                               output_dict=True, zero_division=0)}


def detection_metrics(audit):
    """Metrics use attack provenance, never the detector's prediction as truth."""
    attack = audit["is_attack"].astype(bool)
    flagged = audit["disposition"].isin(["quarantined", "rejected"])
    tp = int((attack & flagged).sum()); fp = int((~attack & flagged).sum())
    attack_n = int(attack.sum()); benign_n = int((~attack).sum())
    return {
        "detection_precision": tp / int(flagged.sum()) if int(flagged.sum()) else 0.0,
        "detection_recall": tp / attack_n if attack_n else 0.0,
        "false_positive_rate": fp / benign_n if benign_n else 0.0,
        "attack_acceptance_rate": int((attack & (audit.disposition == "accepted")).sum()) / attack_n if attack_n else 0.0,
        "benign_rejection_rate": int((~attack & (audit.disposition == "rejected")).sum()) / benign_n if benign_n else 0.0,
        "quarantine_rate": int((audit.disposition == "quarantined").sum()) / len(audit) if len(audit) else 0.0,
    }
