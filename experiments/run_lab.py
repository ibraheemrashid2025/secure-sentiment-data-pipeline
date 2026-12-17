"""Compatibility entry point for the documented experiments path."""
import runpy
from pathlib import Path
runpy.run_path(Path(__file__).resolve().parents[1] / "run_lab.py", run_name="__main__")
