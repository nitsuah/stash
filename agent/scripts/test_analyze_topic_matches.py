"""pytest coverage analyze-topic-matches.py: load_topics, collect_candidates, analyze."""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("analyze_topic_matches", os.path.join(HERE, "analyze-topic-matches.py"))
atm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(atm)


def test_load_topics_reads_patterns():
    topics = atm.load_topics()
    assert isinstance(topics, dict)
    assert len(topics) > 1
    patterns = set()
    for name, rx in topics.items():
        assert isinstance(name, str)
        assert hasattr(rx, "search")
        patterns.add(rx.pattern)
    assert not all(p == ".*" for p in patterns), "all patterns are trivial '.*'"


def test_collect_candidates_skips_core_and_topic_dirs():
    candidates = atm.collect_candidates()
    assert isinstance(candidates, list)
    for rel, hay in candidates:
        assert isinstance(rel, str)
        assert isinstance(hay, str)
        # core docs skipped
        stem = os.path.basename(rel)[:-3].lower()
        assert stem not in atm.CORE_DOCS
        # topic dirs skipped
        assert not atm.SKIP_TOPIC.search(rel)


def test_analyze_reports_zero_hit_and_unmatched():
    hits, unmatched = atm.analyze()
    assert isinstance(hits, dict)
    assert isinstance(unmatched, list)
    # every topic has a hit list (maybe empty)
    for name, _rx in atm.load_topics().items():
        assert name in hits
    # zero-hit topics are a subset of all topics
    zero = [n for n, v in hits.items() if len(v) == 0]
    for z in zero:
        assert z in atm.load_topics()
    # at least one topic should have hits (vault has content matching topics)
    assert any(len(v) > 0 for v in hits.values()), "no topic matched any note"


def test_analyze_matches_known_pattern(monkeypatch):
    """Verify analyze() correctly matches a known topic pattern against a known note."""
    import re

    # mock topic with a simple pattern
    mock_topics = {"test-topic": re.compile(r"test-pattern", re.IGNORECASE)}
    # mock candidates: one matching, one not
    mock_candidates = [
        ("notes/matching-note.md", "this has test-pattern in it"),
        ("notes/non-matching.md", "nothing here"),
    ]

    monkeypatch.setattr(atm, "load_topics", lambda: mock_topics)
    monkeypatch.setattr(atm, "collect_candidates", lambda: mock_candidates)

    hits, unmatched = atm.analyze()

    assert "test-topic" in hits
    assert len(hits["test-topic"]) == 1
    assert hits["test-topic"][0] == "notes/matching-note.md"
    assert "notes/non-matching.md" in unmatched
