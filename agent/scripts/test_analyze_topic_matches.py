"""pytest coverage for analyze-topic-matches.py using isolated vault fixtures."""
import importlib.util
import os
import re
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("analyze_topic_matches", os.path.join(HERE, "analyze-topic-matches.py"))
atm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(atm)


def test_load_topics_reads_only_opening_frontmatter(tmp_path, monkeypatch):
    topics_dir = tmp_path / "topics"
    topics_dir.mkdir()
    (topics_dir / "topic-single.md").write_text(
        "---\nkind: topic\nmatch: '\\btest\\w*\\b'\n---\n# Topic\nmatch: 'body-must-not-be-read'\n",
        encoding="utf-8",
    )
    (topics_dir / "topic-double.md").write_text(
        '---\nmatch: "playwright|vitest" # inline comment\n---\n# Topic\n',
        encoding="utf-8",
    )
    (topics_dir / "topic-plain.md").write_text(
        "---\nmatch: pytest  # trailing comment\n---\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(atm, "TOPICS_DIR", str(topics_dir))

    topics = atm.load_topics()
    assert set(topics) == {"single", "double", "plain"}
    assert topics["single"].search("tests")
    assert topics["double"].search("vitest")
    assert topics["plain"].search("pytest")
    assert not topics["single"].search("body-must-not-be-read")


def test_load_topics_warns_for_missing_and_invalid_patterns(tmp_path, monkeypatch, capsys):
    topics_dir = tmp_path / "topics"
    topics_dir.mkdir()
    (topics_dir / "topic-missing.md").write_text("---\ntitle: missing\n---\n", encoding="utf-8")
    (topics_dir / "topic-invalid.md").write_text("---\nmatch: '['\n---\n", encoding="utf-8")
    monkeypatch.setattr(atm, "TOPICS_DIR", str(topics_dir))

    assert atm.load_topics() == {}
    warning = capsys.readouterr().err
    assert "no match pattern in topic-missing.md" in warning
    assert "invalid regex in topic-invalid.md" in warning


def test_collect_candidates_skips_core_generated_and_topic_paths(tmp_path, monkeypatch):
    (tmp_path / "topics").mkdir()
    (tmp_path / "notes").mkdir()
    (tmp_path / "node_modules" / "pkg").mkdir(parents=True)
    (tmp_path / "README.md").write_text("# Core", encoding="utf-8")
    (tmp_path / "topics" / "topic-auth.md").write_text("---\nmatch: auth\n---", encoding="utf-8")
    (tmp_path / "notes" / "auth-flow.md").write_text("### Authentication details\n", encoding="utf-8")
    (tmp_path / "node_modules" / "pkg" / "ignored.md").write_text("# Ignored", encoding="utf-8")
    monkeypatch.setattr(atm, "VAULT", str(tmp_path))
    monkeypatch.setattr(atm, "TOPICS_DIR", str(tmp_path / "topics"))

    candidates = atm.collect_candidates()
    assert candidates == [("notes/auth-flow.md", "auth flow authentication details")]


def test_collect_candidates_warns_and_skips_unreadable_file(tmp_path, monkeypatch, capsys):
    (tmp_path / "broken.md").write_text("# Broken", encoding="utf-8")
    monkeypatch.setattr(atm, "VAULT", str(tmp_path))
    original_open = open

    def failing_open(path, *args, **kwargs):
        if os.fspath(path) == os.fspath(tmp_path / "broken.md"):
            raise OSError("permission denied")
        return original_open(path, *args, **kwargs)

    import builtins
    monkeypatch.setattr(builtins, "open", failing_open)
    assert atm.collect_candidates() == []
    assert "cannot read candidate broken.md" in capsys.readouterr().err


def test_analyze_matches_known_pattern_and_reports_unmatched(monkeypatch, capsys):
    monkeypatch.setattr(atm, "load_topics", lambda: {"test-topic": re.compile("test-pattern", re.IGNORECASE)})
    monkeypatch.setattr(atm, "collect_candidates", lambda: [
        ("notes/matching-note.md", "this has test-pattern in it"),
        ("notes/non-matching.md", "nothing here"),
    ])

    hits, unmatched = atm.analyze()
    assert hits["test-topic"] == ["notes/matching-note.md"]
    assert unmatched == ["notes/non-matching.md"]
    assert "test-topic: 1" in capsys.readouterr().out


def test_heading_extraction_includes_level_three_to_six():
    text = "## Heading two\n### Heading three\n#### Heading four\n"
    assert atm.HEADING_RE.findall(text) == ["Heading two", "Heading three", "Heading four"]
