"""Lab 7 runner. All modes use the same saved clean IMDb splits and untouched test set."""
import argparse
import json
import time
from pathlib import Path
import pandas as pd

from src.attacks import create_attacked_training
from src.data import prepare_splits
from src.defenses import preprocess
from src.evaluate import detection_metrics
from src.report import write_report
from src.train import fit_and_evaluate

ROOT = Path(__file__).resolve().parent


def load_config(): return json.loads((ROOT / "config.json").read_text(encoding="utf-8"))


def _run(mode, config, disabled=None):
    started = time.perf_counter(); results = ROOT / "results" / "lab7"
    train, validation, test, loading = prepare_splits(config, ROOT)
    baseline_accepted, baseline_audit = preprocess(train, config, "naive")
    _, _, baseline = fit_and_evaluate(baseline_accepted, test, config["seed"])
    if mode == "benign":
        run_id, report = write_report(results, mode, "naive", config, baseline_audit, baseline, extra={"loading": loading, "split_sizes": {"train": len(train), "validation": len(validation), "test": len(test)}})
        return run_id, report
    attacked, manifest = create_attacked_training(train, config)
    manifest.to_csv(results / "attack_manifest.csv", index=False)
    pipeline = "naive" if mode == "attack" else "hardened"
    accepted, audit = preprocess(attacked, config, pipeline, disabled)
    _, _, metrics = fit_and_evaluate(accepted, test, config["seed"])
    extra = {"loading": loading, "split_sizes": {"clean_train": len(train), "validation": len(validation), "test": len(test)},
             "detection_metrics": detection_metrics(audit), "attack_type_counts": manifest.attack_type.value_counts().to_dict(),
             "disabled_components": sorted(disabled or []), "runtime_seconds": round(time.perf_counter() - started, 3)}
    run_id, report = write_report(results, mode, pipeline, config, audit, metrics, baseline, extra=extra)
    return run_id, report


def main():
    parser = argparse.ArgumentParser(description="Lab 7 secure data preprocessing")
    parser.add_argument("--mode", required=True, choices=["benign", "attack", "defense", "ablation"])
    args = parser.parse_args(); config = load_config()
    if args.mode == "ablation":
        rows = []
        for component in config["ablation_components"]:
            run_id, report = _run("ablation", config, {component})
            rows.append({"run_id": run_id, "disabled_component": component, **report["counts"],
                         "macro_f1": report["model_metrics"]["macro_f1"], **report["detection_metrics"]})
        output = ROOT / "results" / "lab7"; output.mkdir(parents=True, exist_ok=True)
        pd.DataFrame(rows).to_csv(output / "ablation_summary.csv", index=False)
        print("ABLATION COMPLETE\n" + pd.DataFrame(rows).to_string(index=False)); return
    run_id, report = _run(args.mode, config)
    print(json.dumps({"run_id": run_id, "mode": args.mode, "counts": report["counts"], "model_metrics": report["model_metrics"],
                      "detection_metrics": report.get("detection_metrics")}, indent=2, default=str))


if __name__ == "__main__": main()
