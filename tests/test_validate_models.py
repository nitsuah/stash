"""Characterization tests for validate models (Status, Result, Suite, SYMBOL).

These tests capture the exact behavior of the models before they are moved
to atlassian.jira.validate_models, ensuring the move is a pure refactor.
"""

import sys
from contextlib import redirect_stdout
from io import StringIO

# Import from the original module first (unmoved code)
from atlassian.jira.validate_project import (
    _USE_UTF8 as ORI_USE_UTF8,
    Result as ORI_Result,
    Status as ORI_Status,
    Suite as ORI_Suite,
    SYMBOL as ORI_SYMBOL,
)


def test_status_values():
    """Status enum has exactly PASS, FAIL, SKIP, WARN."""
    assert ORI_Status.PASS.value == "PASS"
    assert ORI_Status.FAIL.value == "FAIL"
    assert ORI_Status.SKIP.value == "SKIP"
    assert ORI_Status.WARN.value == "WARN"
    assert len(ORI_Status) == 4


def test_symbol_has_entry_for_all_statuses():
    """SYMBOL dict has an entry for all four Status values."""
    assert ORI_Status.PASS in ORI_SYMBOL
    assert ORI_Status.FAIL in ORI_SYMBOL
    assert ORI_Status.SKIP in ORI_SYMBOL
    assert ORI_Status.WARN in ORI_SYMBOL
    assert len(ORI_SYMBOL) == 4


def test_suite_add_appends_result_and_prints():
    """Suite.add appends result, prints formatted line, writes to log."""
    s = ORI_Suite("Test Suite")
    r = ORI_Result("Test check", ORI_Status.PASS, "all good")

    captured = StringIO()
    with redirect_stdout(captured):
        returned = s.add(r)

    assert returned is r
    assert len(s.results) == 1
    assert s.results[0] is r

    output = captured.getvalue().strip()
    # Format: "  [<symbol>] <name>: <message>"
    assert "[✓]" in output or "[P]" in output  # UTF-8 or fallback
    assert "Test check" in output
    assert "all good" in output


def test_suite_add_writes_to_log():
    """Suite.add writes the same line to its internal log."""
    s = ORI_Suite("Test Suite")
    r = ORI_Result("Test check", ORI_Status.PASS, "all good")

    captured = StringIO()
    with redirect_stdout(captured):
        s.add(r)

    log_content = s._log.getvalue().strip()
    output = captured.getvalue().strip()

    assert log_content == output


def test_suite_add_prints_details_only_for_fail_and_warn():
    """Details line printed only for FAIL and WARN statuses."""
    for status, should_print in [
        (ORI_Status.PASS, False),
        (ORI_Status.SKIP, False),
        (ORI_Status.FAIL, True),
        (ORI_Status.WARN, True),
    ]:
        s = ORI_Suite("Test Suite")
        r = ORI_Result("Test check", status, "message", details="extra info")

        captured = StringIO()
        with redirect_stdout(captured):
            s.add(r)

        output = captured.getvalue()
        detail_line = "      → extra info"
        if should_print:
            assert detail_line in output
        else:
            assert detail_line not in output


def test_suite_properties_count_correctly():
    """passed, failed, warned, skipped properties count correctly for mixed results."""
    s = ORI_Suite("Test Suite")
    s.add(ORI_Result("p1", ORI_Status.PASS, "ok"))
    s.add(ORI_Result("p2", ORI_Status.PASS, "ok"))
    s.add(ORI_Result("f1", ORI_Status.FAIL, "bad"))
    s.add(ORI_Result("w1", ORI_Status.WARN, "careful"))
    s.add(ORI_Result("s1", ORI_Status.SKIP, "skipped"))

    assert s.passed == 2
    assert s.failed == 1
    assert s.warned == 1
    assert s.skipped == 1


def test_new_module_identity():
    """After move, new module exports identical objects."""
    # This will be verified after the move - for now just ensure
    # the original module has all expected exports
    from atlassian.jira.validate_project import (
        Result,
        Status,
        Suite,
        SYMBOL,
        _USE_UTF8,
    )

    # Verify they're the same objects we tested above
    assert Result is ORI_Result
    assert Status is ORI_Status
    assert Suite is ORI_Suite
    assert SYMBOL is ORI_SYMBOL
    # _USE_UTF8 is a module-level variable
    assert (sys.stdout.encoding and sys.stdout.encoding.lower().startswith("utf")) == _USE_UTF8


if __name__ == "__main__":
    # Run tests manually if executed directly
    import pytest
    sys.exit(pytest.main([__file__, "-v"]))
