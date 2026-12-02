"""
Jira Project Configuration Validator - Result Models
Self-contained result models extracted from validate_project.py.
"""

import sys
from dataclasses import dataclass, field
from enum import Enum
from io import StringIO
from typing import Any, TextIO


# Force UTF-8 output on Windows so symbols render correctly
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # type: ignore
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")  # type: ignore


# ---------------------------------------------------------------------------
# Result / Suite
# ---------------------------------------------------------------------------


class Status(Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    SKIP = "SKIP"
    WARN = "WARN"


_USE_UTF8 = sys.stdout.encoding and sys.stdout.encoding.lower().startswith("utf")
SYMBOL = {
    Status.PASS: "✓" if _USE_UTF8 else "P",
    Status.FAIL: "✗" if _USE_UTF8 else "F",
    Status.SKIP: "-",
    Status.WARN: "!",
}


@dataclass
class Result:
    name: str
    status: Status
    message: str
    details: Any = None


@dataclass
class Suite:
    name: str
    results: list[Result] = field(default_factory=list)
    _log: TextIO = field(default_factory=StringIO, repr=False)

    def add(self, result: Result) -> Result:
        self.results.append(result)
        line = f"  [{SYMBOL[result.status]}] {result.name}: {result.message}"
        print(line)
        self._log.write(line + "\n")
        if result.details and result.status in (Status.FAIL, Status.WARN):
            detail_line = f"      → {result.details}"
            print(detail_line)
            self._log.write(detail_line + "\n")
        return result

    @property
    def passed(self) -> int:
        return sum(1 for r in self.results if r.status == Status.PASS)

    @property
    def failed(self) -> int:
        return sum(1 for r in self.results if r.status == Status.FAIL)

    @property
    def warned(self) -> int:
        return sum(1 for r in self.results if r.status == Status.WARN)

    @property
    def skipped(self) -> int:
        return sum(1 for r in self.results if r.status == Status.SKIP)
