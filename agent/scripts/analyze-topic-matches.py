#!/usr/bin/env python3
"""Analyze topic regex matches across the vault.

Loads patterns from agent/topics/topic-*.md frontmatter `match: '<regex>'`,
scans all vault .md files (file name + first 6 headings), and prints:
  per-topic hit counts, zero-hit topics (noise), and unmatched notes (misses).
"""
import os
import re
import sys
from collections import defaultdict

VAULT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TOPICS_DIR = os.path.join(VAULT, "topics")

CORE_DOCS = {"readme", "roadmap", "tasks", "features", "changelog", "metrics", "index", "claude", "agents"}
SKIP_TOPIC = re.compile(
    r"^(reports/|notes/|templates/|topics/|scripts/|logs/|Nexus/|projects/KB/)|^repos/[^/]+\.md$"
    r"|^(VAULT-MAP|AGENT-MAIN)\.md$"
)
HEADING_RE = re.compile(r"^#{1,2}[ \t]+(.+)$", re.MULTILINE)
MATCH_RE = re.compile(r"^---\n(?:.*?\n)*?match:\s*[\"']?([^\n\"']*)[\"']?\s*\n(?:.*?\n)*?---", re.MULTILINE | re.DOTALL)

ALWAYS_GENERATED = {"node_modules", ".git", "dist", "build", "out", "coverage", ".pytest_cache", ".mypy_cache", ".ruff_cache", "__pycache__"}
NESTED_OUTPUT = re.compile(r"^(dist|build|out).*")


def is_generated_dir(parent, name):
    """Return True if this directory should be excluded from the scan."""
    if name in ALWAYS_GENERATED:
        return True
    return NESTED_OUTPUT.fullmatch(name) is not None and os.path.abspath(parent) != VAULT


def md_files(folder):
    out = []
    for dp, dn, fn in os.walk(os.path.join(VAULT, folder)):
        dn[:] = sorted(d for d in dn if not d.startswith(".") and not is_generated_dir(dp, d))
        for f in fn:
            if f.endswith(".md"):
                rel = os.path.relpath(os.path.join(dp, f), VAULT).replace(os.sep, "/")
                out.append(rel)
    return sorted(out)


def load_topics():
    topics = {}
    for f in sorted(os.listdir(TOPICS_DIR)):
        if f.startswith("topic-") and f.endswith(".md"):
            path = os.path.join(TOPICS_DIR, f)
            with open(path, encoding="utf-8") as fp:
                text = fp.read()
            m = MATCH_RE.search(text)
            if m:
                name = f[6:-3]
                try:
                    topics[name] = re.compile(m.group(1), re.IGNORECASE)
                except re.error as e:
                    print(f"Warning: invalid regex in {f}: {e}", file=sys.stderr)
    return topics


def collect_candidates():
    """Return list of (rel_path, searchable_text) for all non-skipped .md files."""
    candidates = []
    for rel in md_files(""):
        if SKIP_TOPIC.search(rel):
            continue
        stem = os.path.basename(rel)[:-3].lower()
        if stem in CORE_DOCS:
            continue
        with open(os.path.join(VAULT, rel), encoding="utf-8") as fp:
            text = fp.read()
        heads = " ".join(HEADING_RE.findall(text)[:6])
        hay = (stem.replace("_", " ").replace("-", " ") + " " + heads).lower()
        candidates.append((rel, hay))
    return candidates


def analyze():
    topics = load_topics()
    candidates = collect_candidates()

    hits = defaultdict(list)
    for name, rx in topics.items():
        for rel, hay in candidates:
            if rx.search(hay):
                hits[name].append(rel)

    matched = {rel for rels in hits.values() for rel in rels}
    all_notes = {rel for rel, _ in candidates}
    unmatched = sorted(all_notes - matched)

    print("=== Topic hit counts ===")
    for name in sorted(topics):
        count = len(hits[name])
        print(f"  {name}: {count}")
        if count == 0:
            print("    (ZERO HIT - noise pattern)")

    print("\n=== Zero-hit topics (noise) ===")
    zero = [name for name in sorted(topics) if len(hits[name]) == 0]
    if zero:
        for name in zero:
            print(f"  {name}")
    else:
        print("  (none)")

    print(f"\n=== Unmatched notes (misses): {len(unmatched)} ===")
    for rel in unmatched[:50]:
        print(f"  {rel}")
    if len(unmatched) > 50:
        print(f"  ... and {len(unmatched) - 50} more")

    return hits, unmatched


if __name__ == "__main__":
    analyze()
