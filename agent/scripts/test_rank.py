"""Tests for bounty-radar rank module."""
import importlib.util
import json
import sys
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
RANK_PATH = HERE.parent.parent / "agent" / "projects" / "MM" / "bounty-radar" / "rank.py"
SPEC = importlib.util.spec_from_file_location("rank", RANK_PATH)
RANK = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(RANK)


def run_main(glob_return, read_text_side_effect):
    """Run rank.main() with mocked Path.glob and Path.read_text."""
    with patch("pathlib.Path.glob", return_value=glob_return):
        with patch("pathlib.Path.read_text", side_effect=read_text_side_effect):
            import io
            old_stdout = sys.stdout
            sys.stdout = io.StringIO()
            try:
                RANK.main()
                return sys.stdout.getvalue()
            finally:
                sys.stdout = old_stdout


def test_normal_case():
    """Normal case: $500 with 4 comments = score 100."""
    glob_return = [Path("raw/1.json")]
    read_text_return = json.dumps([{
        "url": "u1",
        "title": "Fix bug $500",
        "commentsCount": 4,
        "repository": {"nameWithOwner": "org/repo"}
    }])
    output = run_main(glob_return, [read_text_return])
    assert output == "score\tusd\tcomments\trepo\ttitle\turl\n100\t500\t4\torg/repo\tFix bug $500\tu1\n"


def test_below_minimum():
    """Below $25 minimum: $10 should be filtered out."""
    glob_return = [Path("raw/1.json")]
    read_text_return = json.dumps([{
        "url": "u1",
        "title": "Small $10",
        "commentsCount": 0,
        "repository": {"nameWithOwner": "org/repo"}
    }])
    output = run_main(glob_return, [read_text_return])
    assert output == "score\tusd\tcomments\trepo\ttitle\turl\n"


def test_above_maximum():
    """Above $10000 maximum: $10001 should be filtered out."""
    glob_return = [Path("raw/1.json")]
    read_text_return = json.dumps([{
        "url": "u1",
        "title": "Big $10001",
        "commentsCount": 0,
        "repository": {"nameWithOwner": "org/repo"}
    }])
    output = run_main(glob_return, [read_text_return])
    assert output == "score\tusd\tcomments\trepo\ttitle\turl\n"


def test_exact_low_boundary():
    """Exact low boundary: $25 should be included (score 25)."""
    glob_return = [Path("raw/1.json")]
    read_text_return = json.dumps([{
        "url": "u1",
        "title": "Exact low $25",
        "commentsCount": 0,
        "repository": {"nameWithOwner": "org/repo"}
    }])
    output = run_main(glob_return, [read_text_return])
    assert output == "score\tusd\tcomments\trepo\ttitle\turl\n25\t25\t0\torg/repo\tExact low $25\tu1\n"


def test_exact_high_boundary():
    """Exact high boundary: $10000 should be included (score 10000)."""
    glob_return = [Path("raw/1.json")]
    read_text_return = json.dumps([{
        "url": "u1",
        "title": "Exact high $10000",
        "commentsCount": 0,
        "repository": {"nameWithOwner": "org/repo"}
    }])
    output = run_main(glob_return, [read_text_return])
    assert output == "score\tusd\tcomments\trepo\ttitle\turl\n10000\t10000\t0\torg/repo\tExact high $10000\tu1\n"


def test_comma_in_amount():
    """Comma in amount: $1,000 with 9 comments = score 100."""
    glob_return = [Path("raw/1.json")]
    read_text_return = json.dumps([{
        "url": "u1",
        "title": "Comma $1,000",
        "commentsCount": 9,
        "repository": {"nameWithOwner": "org/repo"}
    }])
    output = run_main(glob_return, [read_text_return])
    assert output == "score\tusd\tcomments\trepo\ttitle\turl\n100\t1000\t9\torg/repo\tComma $1,000\tu1\n"


def test_no_dollar_sign():
    """No dollar sign in title: should be filtered out."""
    glob_return = [Path("raw/1.json")]
    read_text_return = json.dumps([{
        "url": "u1",
        "title": "No dollar here",
        "commentsCount": 0,
        "repository": {"nameWithOwner": "org/repo"}
    }])
    output = run_main(glob_return, [read_text_return])
    assert output == "score\tusd\tcomments\trepo\ttitle\turl\n"


def test_deduplication():
    """Deduplication by URL: last seen wins (Second $200 over First $100)."""
    glob_return = [Path("raw/a.json"), Path("raw/b.json")]
    read_text_returns = [
        json.dumps([{
            "url": "u1",
            "title": "First $100",
            "commentsCount": 0,
            "repository": {"nameWithOwner": "org/repo"}
        }]),
        json.dumps([{
            "url": "u1",
            "title": "Second $200",
            "commentsCount": 0,
            "repository": {"nameWithOwner": "org/repo"}
        }])
    ]
    output = run_main(glob_return, read_text_returns)
    assert output == "score\tusd\tcomments\trepo\ttitle\turl\n200\t200\t0\torg/repo\tSecond $200\tu1\n"


def test_descending_sort():
    """Descending sort by score: input order 100, 50, 200 -> output 200, 100, 50."""
    glob_return = [Path("raw/1.json")]
    read_text_return = json.dumps([
        {"url": "u1", "title": "Score 100 $100", "commentsCount": 0, "repository": {"nameWithOwner": "org/repo"}},
        {"url": "u2", "title": "Score 50 $50", "commentsCount": 0, "repository": {"nameWithOwner": "org/repo"}},
        {"url": "u3", "title": "Score 200 $200", "commentsCount": 0, "repository": {"nameWithOwner": "org/repo"}},
    ])
    output = run_main(glob_return, [read_text_return])
    assert output == (
        "score\tusd\tcomments\trepo\ttitle\turl\n"
        "200\t200\t0\torg/repo\tScore 200 $200\tu3\n"
        "100\t100\t0\torg/repo\tScore 100 $100\tu1\n"
        "50\t50\t0\torg/repo\tScore 50 $50\tu2\n"
    )


if __name__ == "__main__":
    test_normal_case()
    test_below_minimum()
    test_above_maximum()
    test_exact_low_boundary()
    test_exact_high_boundary()
    test_comma_in_amount()
    test_no_dollar_sign()
    test_deduplication()
    test_descending_sort()
    print("All tests passed!")
