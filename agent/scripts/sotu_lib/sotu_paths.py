"""Where sotu.py reads from and writes to, relative to the stash checkout."""
from __future__ import annotations

from pathlib import Path

STASH = Path(__file__).resolve().parents[3]
SCOPE = STASH / "agent" / "projects" / "scope.md"
LEDGER = STASH / "agent" / "reports" / "findings-ledger.md"
OUT_DIR = STASH / "agent" / "reports" / "sotu"
