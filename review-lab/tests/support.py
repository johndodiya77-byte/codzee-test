"""Load a fresh copy of the Review Lab app against a temp SQLite database and a synthetic answer key.

Importing `app` reads the answer key and builds the database engine, so the
environment must be set before every import. Tests never read the real
ground_truth.json.
"""

import importlib
import json
import os
import sys
import tempfile
from pathlib import Path


def synthetic_case(key: str, **overrides) -> dict:
    case = {
        "key": key,
        "title": f"Synthetic case {key}",
        "category": "Synthetic",
        "severity": "Minor",
        "target": "Synthetic target used only by tests.",
        "description": "Synthetic description used only by tests.",
        "fixture": "tests/synthetic.py:example",
    }
    case.update(overrides)
    return case


DEFAULT_CASES = [synthetic_case("SEC-01"), synthetic_case("CASE-01"), synthetic_case("BENCH-01")]


class TempLab:
    """A temp directory holding the synthetic answer key and the SQLite database."""

    def __init__(self, cases: list[dict] | None = None):
        self._dir = tempfile.TemporaryDirectory()
        self.root = Path(self._dir.name)
        self.ground_truth = self.root / "ground_truth.json"
        self.database_url = f"sqlite:///{self.root / 'review_lab.db'}"
        self.write_cases(DEFAULT_CASES if cases is None else cases)

    def write_cases(self, cases: list[dict]) -> None:
        self.ground_truth.write_text(json.dumps(cases), encoding="utf-8")

    def load_app(self):
        """Import a fresh `app` module bound to this lab's answer key and database."""
        os.environ["REVIEW_LAB_GROUND_TRUTH"] = str(self.ground_truth)
        os.environ["DATABASE_URL"] = self.database_url
        sys.modules.pop("app", None)
        module = importlib.import_module("app")
        module.app.config.update(TESTING=True, WTF_CSRF_ENABLED=False)
        return module

    def cleanup(self) -> None:
        for name in ("REVIEW_LAB_GROUND_TRUTH", "DATABASE_URL"):
            os.environ.pop(name, None)
        sys.modules.pop("app", None)
        self._dir.cleanup()
