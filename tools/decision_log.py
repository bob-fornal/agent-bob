#!/usr/bin/env python3
"""Compatibility entry point; install the decision-log skill's bundled script."""

from pathlib import Path
import runpy


if __name__ == "__main__":
    runpy.run_path(
        str(Path(__file__).resolve().parents[1] / "claude" / "decision-log" / "scripts" / "decision_log.py"),
        run_name="__main__",
    )
