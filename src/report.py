"""Write actual run reports; raw review text is deliberately omitted from audit CSVs."""
from datetime import datetime, timezone
import json
import platform
import uuid
import pandas as pd
import sklearn


def write_report(output_dir, mode, pipeline, config, audit, model_metrics=None, baseline=None, errors=None, extra=None):
    run_id = f"{mode}-{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}-{uuid.uuid4().hex[:8]}"
    output_dir.mkdir(parents=True, exist_ok=True)
    counts = audit.disposition.value_counts().reindex(["accepted", "quarantined", "rejected"], fill_value=0).to_dict()
    flags = {name: int(audit[name].sum()) for name in ["empty_text", "invalid_label", "exact_duplicate", "near_duplicate", "outlier", "label_alignment"] if name in audit}
    report = {"run_id": run_id, "timestamp_utc": datetime.now(timezone.utc).isoformat(), "mode": mode, "pipeline": pipeline,
              "dataset_identifier": config["dataset_path"], "seed": config["seed"], "configuration": config,
              "counts": {"input": len(audit), **counts}, "rule_counts": flags,
              "model_metrics": model_metrics, "baseline_macro_f1_change": (model_metrics["macro_f1"] - baseline["macro_f1"] if model_metrics and baseline else None),
              "errors": errors or [], "package_versions": {"python": platform.python_version(), "pandas": pd.__version__, "scikit_learn": sklearn.__version__}}
    if extra: report.update(extra)
    audit_cols = [c for c in ["record_id", "original_record_id", "attack_type", "is_attack", "training_label", "disposition", "reason_codes", "near_similarity", "length_z", "alignment_score", "exact_duplicate", "near_duplicate", "outlier", "label_alignment"] if c in audit]
    audit.loc[:, audit_cols].to_csv(output_dir / f"{run_id}_audit.csv", index=False)
    (output_dir / f"{run_id}_report.json").write_text(json.dumps(report, indent=2, default=str), encoding="utf-8")
    return run_id, report
