# Lab 7 — Secure Data Preprocessing with Semantic Validation

This independent Lab 7 workflow uses the supplied `data/raw/IMDB Dataset.csv` (50,000 IMDb reviews) and keeps that raw file unchanged. Labels map as `negative = 0`, `positive = 1`. Before splitting, empty/invalid rows and normalized exact-text duplicates are removed; this is the documented policy for preventing exact duplicate leakage across splits.

## Setup and commands

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python run_lab.py --mode benign
python run_lab.py --mode attack
python run_lab.py --mode defense
python run_lab.py --mode ablation
python -m unittest discover -s tests -v
```

`sample_size` is 2,000 by default for a classroom-friendly runtime. Set it to `0` in `config.json` for the full dataset; the near-duplicate detector deliberately evaluates at most `near_duplicate_max_records` per run, a documented bounded strategy. Every mode regenerates deterministic saved splits in `data/processed/`; attacks affect only the in-memory training copy and the test split stays clean.

## Outputs

Each training run writes an actual unique JSON report and record-level audit CSV in `results/lab7/`. Audits contain IDs, flags, scores, reasons, and dispositions but no review text. Attack provenance is in `results/lab7/attack_manifest.csv` for evaluation. The attack mode runs schema/text/label validation and exact duplicate removal; defense adds TF-IDF character near-duplicate similarity, robust length outliers, and a small transparent sentiment lexicon. Flagged hardened records are quarantined, not claimed to be proven malicious, and excluded from training.

The previous Lab 6 synthetic-data modules and documents remain in place for historical reference; the Lab 7 runner does not use them.
