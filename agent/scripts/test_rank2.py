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


def run_test(name, mock_glob, mock_read_text, mock_now, expected_output):
    """Run a single test case."""
    with patch("rank2.pathlib.Path.glob", mock_glob), \
         patch("rank2.pathlib.Path.read_text", mock_read_text), \
         patch("rank2.datetime.datetime", mock_now):

        # Capture stdout
        import io
        old_stdout = sys.stdout
        sys.stdout = io.StringIO()
        try:
            rank2.main()
            output = sys.stdout.getvalue()
        finally:
            sys.stdout = old_stdout

        if output == expected_output:
            print(f"PASS: {name}")
            return True
        else:
            print(f"FAIL: {name}")
            print(f"  Expected: {expected_output!r}")
            print(f"  Got: {output!r}")
            return False


def main():
    # Base bounty data
    base_bounty = {
        "url": "u1",
        "repository": {"nameWithOwner": "owner/repo"},
        "title": "Fix bug $100",
        "createdAt": "2024-01-10T00:00:00Z",
        "commentsCount": 5
    }

    # Fixed datetime for tests
    fixed_now = datetime.datetime(2024, 1, 20, 0, 0, 0, tzinfo=datetime.timezone.utc)

    # Create a mock datetime class that wraps the real one
    class MockDatetime(datetime.datetime):
        @classmethod
        def now(cls, tz=None):
            return fixed_now

    all_passed = True

    # Test 1: normal case - should produce output with data row
    mock_path = MagicMock(spec=pathlib.Path)
    mock_path.read_text.return_value = json.dumps([base_bounty])
    mock_glob = MagicMock(return_value=[mock_path])
    mock_read_text = MagicMock(return_value=json.dumps([base_bounty]))

    # score = 100 // (5+1) = 16, age = 10 days
    expected = "score\tusd\tcomments\tage_days\trepo\ttitle\turl\n16\t100\t5\t10\towner/repo\tFix bug $100\tu1\n"
    all_passed &= run_test("normal case", mock_glob, mock_read_text, MockDatetime, expected)

    # Test 2: usd < 40 filtered out (title "$30")
    bounty_usd_low = {**base_bounty, "title": "Fix bug $30"}
    mock_path.read_text.return_value = json.dumps([bounty_usd_low])
    mock_read_text = MagicMock(return_value=json.dumps([bounty_usd_low]))
    expected_header_only = "score\tusd\tcomments\tage_days\trepo\ttitle\turl\n"
    all_passed &= run_test("usd < 40 filtered", mock_glob, mock_read_text, MockDatetime, expected_header_only)

    # Test 3: usd > 1500 filtered out (title "$2000")
    bounty_usd_high = {**base_bounty, "title": "Fix bug $2000"}
    mock_path.read_text.return_value = json.dumps([bounty_usd_high])
    mock_read_text = MagicMock(return_value=json.dumps([bounty_usd_high]))
    all_passed &= run_test("usd > 1500 filtered", mock_glob, mock_read_text, MockDatetime, expected_header_only)

    # Test 4: comments > 12 filtered out (commentsCount=13)
    bounty_comments_high = {**base_bounty, "commentsCount": 13}
    mock_path.read_text.return_value = json.dumps([bounty_comments_high])
    mock_read_text = MagicMock(return_value=json.dumps([bounty_comments_high]))
    all_passed &= run_test("comments > 12 filtered", mock_glob, mock_read_text, MockDatetime, expected_header_only)

    # Test 5: age > 60 filtered out (createdAt="2023-11-10T00:00:00Z" -> age=71 days from 2024-01-20)
    bounty_old = {**base_bounty, "createdAt": "2023-11-10T00:00:00Z"}
    mock_path.read_text.return_value = json.dumps([bounty_old])
    mock_read_text = MagicMock(return_value=json.dumps([bounty_old]))
    all_passed &= run_test("age > 60 filtered", mock_glob, mock_read_text, MockDatetime, expected_header_only)

    # Test 6: BAD_REPOS filtered out (repo="bounty-plaza/foo")
    bounty_bad_repo = {**base_bounty, "repository": {"nameWithOwner": "bounty-plaza/foo"}}
    mock_path.read_text.return_value = json.dumps([bounty_bad_repo])
    mock_read_text = MagicMock(return_value=json.dumps([bounty_bad_repo]))
    all_passed &= run_test("BAD_REPOS filtered", mock_glob, mock_read_text, MockDatetime, expected_header_only)

    # Test 7: edge max usd=1500 parsed (title "Reward $ 1,500")
    bounty_edge = {**base_bounty, "title": "Reward $ 1,500"}
    mock_path.read_text.return_value = json.dumps([bounty_edge])
    mock_read_text = MagicMock(return_value=json.dumps([bounty_edge]))
    # score = 1500 // (5+1) = 250
    expected_edge = "score\tusd\tcomments\tage_days\trepo\ttitle\turl\n250\t1500\t5\t10\towner/repo\tReward $ 1,500\tu1\n"
    all_passed &= run_test("edge max usd=1500", mock_glob, mock_read_text, MockDatetime, expected_edge)

    # Test 8: inclusive boundary usd=40 (min) should pass
    bounty_usd_min = {**base_bounty, "title": "Fix bug $40"}
    mock_path.read_text.return_value = json.dumps([bounty_usd_min])
    mock_read_text = MagicMock(return_value=json.dumps([bounty_usd_min]))
    # score = 40 // (5+1) = 6
    expected_usd_min = "score\tusd\tcomments\tage_days\trepo\ttitle\turl\n6\t40\t5\t10\towner/repo\tFix bug $40\tu1\n"
    all_passed &= run_test("boundary usd=40 passes", mock_glob, mock_read_text, MockDatetime, expected_usd_min)

    # Test 9: inclusive boundary comments=12 (max) should pass
    bounty_comments_max = {**base_bounty, "commentsCount": 12}
    mock_path.read_text.return_value = json.dumps([bounty_comments_max])
    mock_read_text = MagicMock(return_value=json.dumps([bounty_comments_max]))
    # score = 100 // (12+1) = 7
    expected_comments_max = "score\tusd\tcomments\tage_days\trepo\ttitle\turl\n7\t100\t12\t10\towner/repo\tFix bug $100\tu1\n"
    all_passed &= run_test("boundary comments=12 passes", mock_glob, mock_read_text, MockDatetime, expected_comments_max)

    # Test 10: inclusive boundary age=60 (max) should pass
    # fixed_now = 2024-01-20, age=60 means createdAt = 2023-11-20
    bounty_age_max = {**base_bounty, "createdAt": "2023-11-20T00:00:00Z"}
    mock_path.read_text.return_value = json.dumps([bounty_age_max])
    mock_read_text = MagicMock(return_value=json.dumps([bounty_age_max]))
    # score = 100 // (5+1) = 16, age = 60 days
    expected_age_max = "score\tusd\tcomments\tage_days\trepo\ttitle\turl\n16\t100\t5\t60\towner/repo\tFix bug $100\tu1\n"
    all_passed &= run_test("boundary age=60 passes", mock_glob, mock_read_text, MockDatetime, expected_age_max)

    # Test 11: two bounties sorted by descending score
    bounty1 = {**base_bounty, "title": "Fix bug $100", "url": "u1"}  # score = 100//6 = 16
    bounty2 = {**base_bounty, "title": "Fix bug $200", "url": "u2", "commentsCount": 4}  # score = 200//5 = 40
    mock_path.read_text.return_value = json.dumps([bounty1, bounty2])
    mock_read_text = MagicMock(return_value=json.dumps([bounty1, bounty2]))
    # Expect bounty2 (score 40) first, then bounty1 (score 16)
    expected_sort = (
        "score\tusd\tcomments\tage_days\trepo\ttitle\turl\n"
        "40\t200\t4\t10\towner/repo\tFix bug $200\tu2\n"
        "16\t100\t5\t10\towner/repo\tFix bug $100\tu1\n"
    )
    all_passed &= run_test("descending score order", mock_glob, mock_read_text, MockDatetime, expected_sort)

    if all_passed:
        print("\nAll tests passed!")
        sys.exit(0)
    else:
        print("\nSome tests failed!")
        sys.exit(1)


if __name__ == "__main__":
    main()
