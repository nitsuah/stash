#!/usr/bin/env python3
"""Analyze topic regex matches across the vault.

Loads patterns from agent/topics/topic-*.md frontmatter, scans eligible vault
Markdown files (filename + first six headings), and reports hits and misses.
"""
import os
import re
import sys
from collections import defaultdict

# Match the vault root used by build-vault-indexes.py and find-orphans.py.
VAULT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TOPICS_DIR = os.path.join(VAULT, "topics")

CORE_DOCS = {"readme", "roadmap", "tasks", "features", "changelog", "metrics", "index", "claude", "agents"}
SKIP_TOPIC = re.compile(
    r"^(reports/|notes/|templates/|topics/|scripts/|logs/|Nexus/|projects/KB/)|^repos/[^/]+\.md$"
    r"|^(VAULT-MAP|AGENT-MAIN)\.md$"
)
HEADING_RE = re.compile(r"^#{1,6}[ \t]+([^\r\n]+)$", re.MULTILINE)

ALWAYS_GENERATED = {"node_modules", ".git", "dist", "build", "out", "coverage", ".pytest_cache", ".mypy_cache", ".ruff_cache", "__pycache__"}
NESTED_OUTPUT = re.compile(r"^(dist|build|out).*")


def is_generated_dir(parent, name):
    """Return True if this directory should be excluded from the scan."""
    if name in ALWAYS_GENERATED:
        return True
    return NESTED_OUTPUT.fullmatch(name) is not None and os.path.abspath(parent) != VAULT


def md_files(folder):
    """List Markdown files beneath a vault-relative folder, in stable order."""
    out = []
    for dp, dn, fn in os.walk(os.path.join(VAULT, folder)):
        dn[:] = sorted(d for d in dn if not d.startswith(".") and not is_generated_dir(dp, d))
        for filename in fn:
            if filename.endswith(".md"):
                rel = os.path.relpath(os.path.join(dp, filename), VAULT).replace(os.sep, "/")
                out.append(rel)
    return sorted(out)


def extract_match_pattern(text):
    """Read only the opening YAML-like frontmatter block; never scan note body text."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    closing = next((i for i, line in enumerate(lines[1:], 1) if line.strip() == "---"), None)
    if closing is None:
        return None

    for line in lines[1:closing]:
        match = re.match(r"^[ \t]*match[ \t]*:[ \t]*(.*?)[ \t]*$", line)
        if not match:
            continue
        value = match.group(1).strip()
        if value.startswith(("'", '"')):
            quote = value[0]
            closing = value.find(quote, 1)
            value = value[1:closing] if closing > 0 else ""
        else:
            value = re.split(r"[ \t]+#", value, maxsplit=1)[0].rstrip()
        return value or None
    return None


def load_topics():
    """Load valid topic patterns and warn on missing or invalid frontmatter."""
    topics = {}
    try:
        filenames = sorted(os.listdir(TOPICS_DIR))
    except OSError as exc:
        print(f"Warning: cannot list topic directory {TOPICS_DIR}: {exc}", file=sys.stderr)
        return topics

    for filename in filenames:
        if not (filename.startswith("topic-") and filename.endswith(".md")):
            continue
        path = os.path.join(TOPICS_DIR, filename)
        try:
            with open(path, encoding="utf-8") as fp:
                text = fp.read()
        except (OSError, UnicodeDecodeError) as exc:
            print(f"Warning: cannot read {filename}: {exc}", file=sys.stderr)
            continue

        pattern = extract_match_pattern(text)
        if not pattern:
            print(f"Warning: no match pattern in {filename}", file=sys.stderr)
            continue
        try:
            topics[filename[6:-3]] = re.compile(pattern, re.IGNORECASE)
        except re.error as exc:
            print(f"Warning: invalid regex in {filename}: {exc}", file=sys.stderr)
    return topics


def collect_candidates():
    """Return (relative path, searchable text) for all non-skipped Markdown files."""
    candidates = []
    for rel in md_files(""):
        if SKIP_TOPIC.search(rel):
            continue
        stem = os.path.basename(rel)[:-3].lower()
        if stem in CORE_DOCS:
            continue
        try:
            with open(os.path.join(VAULT, rel), encoding="utf-8") as fp:
                text = fp.read()
        except (OSError, UnicodeDecodeError) as exc:
            print(f"Warning: cannot read candidate {rel}: {exc}", file=sys.stderr)
            continue
        headings = " ".join(HEADING_RE.findall(text)[:6])
        haystack = (stem.replace("_", " ").replace("-", " ") + " " + headings).lower()
        candidates.append((rel, haystack))
    return candidates


def analyze():
    """Return per-topic hits and notes that no topic matched."""
    topics = load_topics()
    candidates = collect_candidates()

    hits = defaultdict(list)
    for name, pattern in topics.items():
        for rel, haystack in candidates:
            if pattern.search(haystack):
                hits[name].append(rel)

    matched = {rel for paths in hits.values() for rel in paths}
    unmatched = sorted({rel for rel, _ in candidates} - matched)

    print("=== Topic hit counts ===")
    for name in sorted(topics):
        count = len(hits[name])
        print(f"  {name}: {count}")
        if count == 0:
            print("    (ZERO HIT - noise pattern)")

    print("\n=== Zero-hit topics (noise) ===")
    zero = [name for name in sorted(topics) if not hits[name]]
    for name in zero:
        print(f"  {name}")
    if not zero:
        print("  (none)")

    print(f"\n=== Unmatched notes (misses): {len(unmatched)} ===")
    for rel in unmatched[:50]:
        print(f"  {rel}")
    if len(unmatched) > 50:
        print(f"  ... and {len(unmatched) - 50} more")
    return hits, unmatched


if __name__ == "__main__":
    analyze()
