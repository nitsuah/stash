"""Log-file report and console summary for the validator."""

import os
from datetime import datetime, timezone

try:
    from .validate_models import SYMBOL, Status, Suite
except ImportError:  # script mode
    from validate_models import SYMBOL, Status, Suite


# ---------------------------------------------------------------------------
# Report writer
# ---------------------------------------------------------------------------

def write_report(suites: list[Suite], project: str, host: str, out_dir: str) -> str:
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    filename = os.path.join(out_dir, f"validator_{project}_{ts}.log")

    total_pass = sum(s.passed for s in suites)
    total_fail = sum(s.failed for s in suites)
    total_warn = sum(s.warned for s in suites)
    total_skip = sum(s.skipped for s in suites)
    overall = "PASS" if total_fail == 0 else "FAIL"

    with open(filename, "w", encoding="utf-8") as fh:
        def w(line: str = "") -> None:
            fh.write(line + "\n")

        w("=" * 70)
        w("JIRA PROJECT CONFIGURATION VALIDATOR")
        w("=" * 70)
        w(f"Host:    {host}")
        w(f"Project: {project}")
        w(f"Run at:  {ts}")
        w(f"Result:  {overall}  ({total_pass}P / {total_fail}F / {total_warn}W / {total_skip}S)")
        w()

        for suite in suites:
            suite_status = "PASS" if suite.failed == 0 else "FAIL"
            w(f"┌─ [{suite_status}] {suite.name}")
        w()
        w("─" * 70)
        w("DETAIL")
        w("─" * 70)

        for suite in suites:
            suite_status = "PASS" if suite.failed == 0 else "FAIL"
            w()
            w(f"[{suite_status}] {suite.name}  "
              f"({suite.passed}P / {suite.failed}F / {suite.warned}W / {suite.skipped}S)")
            w("-" * 50)
            for r in suite.results:
                w(f"  [{r.status.value:4s}] {r.name}: {r.message}")
                if r.details:
                    w(f"         → {r.details}")

        if total_fail:
            w()
            w("=" * 70)
            w("FAILURES")
            w("=" * 70)
            for suite in suites:
                for r in suite.results:
                    if r.status == Status.FAIL:
                        w(f"  {SYMBOL[Status.FAIL]}[{suite.name}] {r.name}: {r.message}")
                        if r.details:
                            w(f"      → {r.details}")

        w()
        w("=" * 70)
        w(f"END  {overall}")
        w("=" * 70)

    return filename


# ---------------------------------------------------------------------------
# Console summary
# ---------------------------------------------------------------------------

def print_summary(suites: list[Suite]) -> int:
    total_pass = sum(s.passed for s in suites)
    total_fail = sum(s.failed for s in suites)
    total_warn = sum(s.warned for s in suites)
    total_skip = sum(s.skipped for s in suites)

    print(f"\n{'='*60}")
    print("SUMMARY")
    print(f"{'='*60}")
    for suite in suites:
        icon = (SYMBOL[Status.PASS] if suite.failed == 0 else SYMBOL[Status.FAIL])
        print(f"  [{icon}] {suite.name:50s}  {suite.passed}P / {suite.failed}F"
              f" / {suite.warned}W / {suite.skipped}S")
    print(f"{'='*60}")
    print(f"  Total: {total_pass}P  {total_fail}F  {total_warn}W  {total_skip}S")
    print(f"{'='*60}")

    if total_fail:
        print("\nFailures:")
        for suite in suites:
            for r in suite.results:
                if r.status == Status.FAIL:
                    print(f"  {SYMBOL[Status.FAIL]}[{suite.name}] {r.name}: {r.message}")
                    if r.details:
                        print(f"      → {r.details}")

    return 1 if total_fail else 0
