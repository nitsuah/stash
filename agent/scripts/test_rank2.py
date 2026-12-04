#!/usr/bin/env python3
"""Tests for rank2.py module."""

import datetime
import json
import pathlib
import sys
from unittest.mock import MagicMock, patch

# Import the rank2 module
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "projects" / "MM" / "bounty-radar"))
import rank2


def run_test(name, mock_glob, mock_read_text, mock_now, expected_output_contains):
    """Run a single test case."""
    with patch("rank2.pathlib.Path.glob", mock_glob), \
         patch("rank2.pathlib.Path.read_text", mock_read_text), \
         patch("rank2.datetime.datetime.now", mock_now):

        # Capture stdout
        import io
        old_stdout = sys.stdout
        sys.stdout = io.StringIO()
        try:
            rank2.main()
            output = sys.stdout.getvalue()
        finally:
            sys.stdout = old_stdout

        if expected_output_contains in output:
            print(f"PASS: {name}")
            return True
        else:
            print(f"FAIL: {name}")
            print(f"  Expected to contain: {expected_output_contains!r}")
            print(f"  Got: {output!r}")
            return False


def main():
    # Mock Path("raw").glob to return [Path("raw/1.json")]
    mock_path = MagicMock(spec=pathlib.Path)
    mock_path.glob.return_value = [pathlib.Path("raw/1.json")]

    # Base bounty data
    base_bounty = {
        "url": "u1",
        "repository": {"nameWithOwner": "owner/repo"},
        "title": "Fix bug $100",
        "createdAt": "2024-01-10T00:00:00Z",
        "commentsCount": 5
    }

    all_passed = True

    # Test 1: normal case - should produce output with data row
    mock_read_text = MagicMock(return_value=json.dumps([base_bounty]))
    mock_now = MagicMock(return_value=datetime.datetime(2024, 1, 20, 0, 0, 0, tzinfo=datetime.timezone.utc))
    mock_glob = MagicMock(return_value=[pathlib.Path("raw/1.json")])

    # score = 100 // (5+1) = 16
    expected = "16\t100\t5\t10\towner/repo\tFix bug $100\tu1"
    all_passed &= run_test("normal case", mock_glob, mock_read_text, mock_now, expected)

    # Test 2: usd < 40 filtered out (title "$30")
    bounty_usd_low = {**base_bounty, "title": "Fix bug $30"}
    mock_read_text = MagicMock(return_value=json.dumps([bounty_usd_low]))
    all_passed &= run_test("usd < 40 filtered", mock_glob, mock_read_text, mock_now, "score\tusd\tcomments\tage_days\trepo\ttitle\turl\n")

    # Test 3: usd > 1500 filtered out (title "$2000")
    bounty_usd_high = {**base_bounty, "title": "Fix bug $2000"}
    mock_read_text = MagicMock(return_value=json.dumps([bounty_usd_high]))
    all_passed &= run_test("usd > 1500 filtered", mock_glob, mock_read_text, mock_now, "score\tusd\tcomments\tage_days\trepo\ttitle\turl\n")

    # Test 4: comments > 12 filtered out (commentsCount=13)
    bounty_comments_high = {**base_bounty, "commentsCount": 13}
    mock_read_text = MagicMock(return_value=json.dumps([bounty_comments_high]))
    all_passed &= run_test("comments > 12 filtered", mock_glob, mock_read_text, mock_now, "score\tusd\tcomments\tage_days\trepo\ttitle\turl\n")

    # Test 5: age > 60 filtered out (createdAt="2023-11-10T00:00:00Z" -> age=71 days from 2024-01-20)
    bounty_old = {**base_bounty, "createdAt": "2023-11-10T00:00:00Z"}
    mock_read_text = MagicMock(return_value=json.dumps([bounty_old]))
    all_passed &= run_test("age > 60 filtered", mock_glob, mock_read_text, mock_now, "score\tusd\tcomments\tage_days\trepo\ttitle\turl\n")

    # Test 6: BAD_REPOS filtered out (repo="bounty-plaza/foo")
    bounty_bad_repo = {**base_bounty, "repository": {"nameWithOwner": "bounty-plaza/foo"}}
    mock_read_text = MagicMock(return_value=json.dumps([bounty_bad_repo]))
    all_passed &= run_test("BAD_REPOS filtered", mock_glob, mock_read_text, mock_now, "score\tusd\tcomments\tage_days\trepo\ttitle\turl\n")

    # Test 7: edge max usd=1500 parsed (title "Reward $ 1,500")
    bounty_edge = {**base_bounty, "title": "Reward $ 1,500"}
    mock_read_text = MagicMock(return_value=json.dumps([bounty_edge]))
    # score = 1500 // (5+1) = 250
    expected_edge = "250\t1500\t5\t10\towner/repo\tReward $ 1,500\tu1"
    all_passed &= run_test("edge max usd=1500", mock_glob, mock_read_text, mock_now, expected_edge)

    # Test 8: two bounties sorted by descending score
    bounty1 = {**base_bounty, "title": "Fix bug $100", "url": "u1"}  # score = 100//6 = 16
    bounty2 = {**base_bounty, "title": "Fix bug $200", "url": "u2", "commentsCount": 4}  # score = 200//5 = 40
    mock_read_text = MagicMock(return_value=json.dumps([bounty1, bounty2]))
    # Expect bounty2 (score 40) first, then bounty1 (score 16)
    expected_sort = "40\t200\t4\t10\towner/repo\tFix bug $200\tu2"
    all_passed &= run_test("descending score order", mock_glob, mock_read_text, mock_now, expected_sort)

    if all_passed:
        print("\nAll tests passed!")
        sys.exit(0)
    else:
        print("\nSome tests failed!")
        sys.exit(1)


if __name__ == "__main__":
    main()
