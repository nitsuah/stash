"""sotu.py pre-step: auto routine health, delta, verify hints. No network: gh is stubbed."""
import datetime as dt
import importlib.util
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("sotu", os.path.join(HERE, "sotu.py"))
sotu = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sotu)

# Patches go on the sotu_lib module where the patched name is looked up.
from sotu_lib import sotu_gh, sotu_routines, sotu_tasks, sotu_verify, sotu_vigil  # noqa: E402

TODAY = dt.date(2026, 10, 30)


def fake_gh(monkeypatch, responses):
    """responses: function(args) -> (rc, stdout, stderr). Records calls."""
    calls = []

    def run(args):
        calls.append(args)
        return responses(args)

    monkeypatch.setattr(sotu_gh, "run_gh", run)
    monkeypatch.setattr(sotu_verify, "run_gh", run)
    return calls


def test_local_task_rows_from_frontmatter(tmp_path):
    (tmp_path / "week-x").mkdir()
    (tmp_path / "week-x" / "SKILL.md").write_text("---\nname: week-x\ndescription: d\n---\nbody\n", encoding="utf-8")
    (tmp_path / "_backup").mkdir()
    (tmp_path / "_backup" / "SKILL.md").write_text("---\nname: nope\n---\n", encoding="utf-8")
    (tmp_path / "nofm").mkdir()
    (tmp_path / "nofm" / "SKILL.md").write_text("no frontmatter", encoding="utf-8")
    rows = sotu.local_task_rows(tmp_path)
    assert [r["name"] for r in rows] == ["nofm", "week-x"]
    assert all(r["status"] == "unknown" and r["last_run"] == "unknown" for r in rows)


def test_local_task_rows_missing_dir(tmp_path):
    assert sotu.local_task_rows(tmp_path / "absent") == []


def test_auto_routines_happy_path(monkeypatch, tmp_path):
    def resp(args):
        if args[0] == "run":
            return 0, json.dumps([{"conclusion": "success", "status": "completed", "createdAt": "2026-10-29T10:00:00Z"}]), ""
        if args[:2] == ["repo", "view"]:
            return 0, json.dumps({"visibility": "PUBLIC"}), ""
        owner = args[args.index("--owner") + 1]
        repos = [{"repository": {"name": "fire"}}, {"repository": {"name": "fire"}}] if owner == "nitsuah" else []
        return 0, json.dumps(repos), ""

    fake_gh(monkeypatch, resp)
    out = sotu.auto_routines(["fire", "vigil"], tmp_path)
    by = {r["name"]: r for r in out["routines"]}
    assert by["obn-health"]["status"] == "succeeded" and by["obn-health"]["last_run"] == "2026-10-29"
    assert by["repo-health issues"]["status"] == "issues" and "fire 2" in by["repo-health issues"]["note"]
    assert out["repo_health_issues"] == {"fire": 2, "vigil": 0}
    assert len(out["repo_health_issue_links"]) == 2
    assert out["repo_health_issue_links"][0]["url"].startswith("https://github.com/")
    assert out["quota"] is None


def test_auto_routines_unknown_when_gh_fails(monkeypatch, tmp_path):
    fake_gh(monkeypatch, lambda a: (1, "", "boom"))
    out = sotu.auto_routines(["fire"], tmp_path)
    assert {r["status"] for r in out["routines"]} == {"unknown"}
    assert out["repo_health_issues"] is None


def test_clean_when_no_issues(monkeypatch, tmp_path):
    fake_gh(monkeypatch, lambda a: (0, "[]", ""))
    rows = {r["name"]: r for r in sotu.auto_routines(["fire"], tmp_path)["routines"]}
    assert rows["repo-health issues"]["status"] == "clean"
    assert rows["obn-health"]["status"] == "unknown"  # empty run list is not a guess


def t(repo, title, prio="P1", status="todo"):
    return {"repo": repo, "title": title, "priority": prio, "status": status, "ref": "TASKS.md:1"}


def test_delta_new_closed_moved():
    prev = {"generated_at": "w1", "tasks": [t("a", "old"), t("a", "stay"), t("a", "mover", "P2")],
            "needs_you": [t("a", "ny-old")], "kickoff": [t("b", "k1")]}
    cur = {"tasks": [t("a", "stay"), t("a", "new"), t("a", "mover", "P1")],
           "needs_you": [], "kickoff": [t("b", "k1")]}
    d = sotu.compute_delta(prev, cur)
    assert [i["title"] for i in d["tasks"]["new"]] == ["new"]
    assert [i["title"] for i in d["tasks"]["closed"]] == ["old"]
    assert d["tasks"]["moved"][0]["from"]["priority"] == "P2" and d["tasks"]["moved"][0]["to"]["priority"] == "P1"
    assert [i["title"] for i in d["needs_you"]["closed"]] == ["ny-old"]
    assert d["kickoff"]["new"] == [] and d["empty"] is False
    md = "\n".join(sotu.delta_markdown(d))
    assert "## Changes since last run" in md and "new" in md


def test_delta_ignores_title_only_changes():
    full = "Principals and API tokens: tables, bootstrap superadmin, per-principal event filtering."
    prev = {"generated_at": "w1", "needs_you": [], "kickoff": [], "tasks": [
        t("a", full[:60] + "..."), {**t("a", "reworded before"), "criteria": "ships"}, t("a", "gone")]}
    cur = {"needs_you": [], "kickoff": [], "tasks": [
        {**t("a", full), "ref": "TASKS.md:9"}, {**t("a", "reworded after"), "criteria": "ships"}, t("a", "brand new")]}
    d = sotu.compute_delta(prev, cur)
    assert [i["title"] for i in d["tasks"]["new"]] == ["brand new"]
    assert [i["title"] for i in d["tasks"]["closed"]] == ["gone"]
    md = " ".join(sotu.delta_markdown(d))
    assert "Tasks added (1)" in md and "Tasks closed (1)" in md


def test_delta_empty_and_no_baseline():
    same = {"generated_at": "w1", "tasks": [t("a", "x")], "needs_you": [], "kickoff": []}
    d = sotu.compute_delta(same, dict(same))
    assert d["empty"] is True
    assert "nothing changed" in "\n".join(sotu.delta_markdown(d))
    nb = sotu.compute_delta(None, same)
    assert nb["empty"] is False and "no previous" in "\n".join(sotu.delta_markdown(nb))


def test_backtick_paths():
    assert sotu._backtick_paths("fix `agent/scripts/x.py` and `foo.md`, not `a b` or `../etc/x.y`") == [
        "agent/scripts/x.py", "foo.md"]


REPOS = {"pub": {"full_name": "nitsuah/pub", "private": False},
         "priv": {"full_name": "nitsuah/priv", "private": True}}


def verify_data(delta):
    return {"generated_at": "now", "delta": delta, "needs_you": [],
            "kickoff": [{**t("pub", "Add retry logic to `src/retry.py` client"), "criteria": None}],
            "tasks": [t("pub", "Add retry logic to `src/retry.py` client"), t("priv", "Rotate webhook secrets"),
                      t("pub", "Low item", "P2")]}


def test_verify_hints_and_skip(monkeypatch):
    def resp(args):
        if args[0] == "pr":
            repo = args[args.index("-R") + 1]
            if repo == "nitsuah/pub":
                return 0, json.dumps([{"number": 7, "title": "feat: retry logic client", "body": "",
                                       "mergedAt": "2026-10-28T00:00:00Z"}]), ""
            return 0, "[]", ""
        return 1, "", "gh: Not Found (HTTP 404)"

    calls = fake_gh(monkeypatch, resp)
    delta = {"previous": "w1", "empty": True, "tasks": {"new": [], "moved": []}}
    v = sotu.build_verify(verify_data(delta), REPOS, TODAY)
    # one pr list per repo, however many items
    assert sorted(c[c.index("-R") + 1] for c in calls if c[0] == "pr") == ["nitsuah/priv", "nitsuah/pub"]
    by = {i["title"]: i for i in v["items"]}
    pub = by["Add retry logic to `src/retry.py` client"]
    assert pub["pr_hints"][0]["number"] == 7 and pub["skip_model"] is False
    assert pub["path_checks"] == [{"path": "src/retry.py", "exists": False}]
    priv = by["Rotate webhook secrets"]
    assert priv["skip_model"] is True and priv["pr_hints"] == []
    assert "Low item" not in by  # P2 not verified
    assert v["all_skip"] is False


def test_private_repo_hints_hide_titles(monkeypatch):
    def resp(args):
        return 0, json.dumps([{"number": 3, "title": "Rotate webhook secrets", "body": "",
                               "mergedAt": "2026-10-29T00:00:00Z"}]), ""

    fake_gh(monkeypatch, resp)
    data = {"generated_at": "n", "delta": {"previous": "w", "empty": True}, "needs_you": [], "kickoff": [],
            "tasks": [t("priv", "Rotate webhook secrets")]}
    v = sotu.build_verify(data, REPOS, TODAY)
    hint = v["items"][0]["pr_hints"][0]
    assert hint["number"] == 3 and "title" not in hint


def test_changed_or_no_baseline_never_skips(monkeypatch):
    fake_gh(monkeypatch, lambda a: (0, "[]", ""))
    d = {"previous": "w", "empty": False, "tasks": {"new": [{"repo": "priv", "title": "Rotate webhook secrets"}],
                                                      "moved": []}}
    v = sotu.build_verify(verify_data(d), REPOS, TODAY)
    assert {i["title"]: i["skip_model"] for i in v["items"]}["Rotate webhook secrets"] is False
    v2 = sotu.build_verify(verify_data({"previous": None, "empty": False}), REPOS, TODAY)
    assert not any(i["skip_model"] for i in v2["items"])


def test_pr_lookup_failure_never_skips(monkeypatch):
    fake_gh(monkeypatch, lambda a: (1, "", "boom"))
    v = sotu.build_verify(verify_data({"previous": "w", "empty": True}), REPOS, TODAY)
    assert all(i["lookup_failed"] and not i["skip_model"] for i in v["items"])


def test_routines_none_and_file_backcompat(tmp_path, monkeypatch):
    monkeypatch.setattr(sotu, "auto_routines", lambda *a, **k: (_ for _ in ()).throw(AssertionError("no auto")))
    f = tmp_path / "r.json"
    f.write_text(json.dumps({"routines": [{"name": "x"}], "quota": {"weekly": 5}}), encoding="utf-8")
    monkeypatch.setattr(sotu, "tracked_repos", lambda: [
        {"repo": "pub", "path": str(tmp_path), "full_name": "nitsuah/pub", "private": False, "scope_tier": "1"}])
    monkeypatch.setattr(sotu, "local_tasks", lambda repos: ([], []))
    monkeypatch.setattr(sotu, "ledger_items", lambda: [])
    d = sotu.build(str(f), False, fetch=False)
    assert d["routines"] == [{"name": "x"}] and d["quota"] == {"weekly": 5}
    assert sotu.build("none", False, fetch=False)["routines"] == []

def test_delta_distinguishes_scope_exclusions_and_kickoff_queue_removals():
    prev = {"generated_at": "w1", "tasks": [t("fire", "still open"), t("bb-mcp", "search_users")],
            "needs_you": [], "kickoff": [t("fire", "queued"), t("bb-mcp", "also queued")]}
    cur = {"scope": {"repos": ["fire"], "excluded": ["bb-mcp"]}, "tasks": [t("fire", "still open")],
           "needs_you": [], "kickoff": []}
    delta = sotu.compute_delta(prev, cur)
    assert [item["title"] for item in delta["tasks"]["closed"]] == []
    assert [item["title"] for item in delta["tasks"]["out_of_scope"]] == ["search_users"]
    assert [item["title"] for item in delta["kickoff"]["removed"]] == ["queued", "also queued"]
    assert "closed" not in delta["kickoff"]
    markdown = "\n".join(sotu.delta_markdown(delta))
    assert "Kickoff removed from queue" in markdown
    assert "Tasks out of scope" in markdown

def test_parse_tasks_preserves_long_titles():
    long_title = "Capture for promo: interactive-3d-scenes, spline-3d-scene-on-3d-route (the `/3d` scene once it loads, ENS registrations, and domain registration) [#568](https://github.com/Nitsuah-Labs/nitsuah-io/issues/568)"
    parsed = sotu.parse_tasks(f"## P1\n- [ ] {long_title}\n", "nitsuah-io", "docs/TASKS.md")
    assert parsed[0]["title"] == long_title


def _ctx(monkeypatch, ctx):
    monkeypatch.setattr(sotu_vigil, "_CONTEXT_CACHE", ctx)


def test_metrics_digest_comes_from_vigil_context(monkeypatch):
    digest = "### Delivery metrics (2026-W48)\n\nclosed 7 issues"
    _ctx(monkeypatch, {"repos": [], "metrics": {"week": "2026-W48", "digest": digest}})
    assert sotu.vigil_metrics_digest().startswith("### Delivery metrics (2026-W48)")


def test_metrics_digest_absent_or_unreadable_is_none(monkeypatch):
    _ctx(monkeypatch, {"repos": [], "metrics": None})
    assert sotu.vigil_metrics_digest() is None
    _ctx(monkeypatch, sotu._CONTEXT_FAILED)  # a failed read is cached so it is not retried per call
    assert sotu.vigil_metrics_digest() is None


def test_markdown_includes_the_digest_section(monkeypatch):
    d = {"generated_at": "t", "source": "local", "counts": {"P0": 0}, "scope": {"tiers": ["1"], "repos": ["vigil"], "excluded": [], "tier_source": "vigil"},
         "needs_you": [], "kickoff": [], "initiatives": [], "routines": [], "aging": [], "tasks": [], "missing_tasks_file": [],
         "metrics_digest": "### Delivery metrics (2026-W48)\n\nclosed 7 issues"}
    md = sotu.to_markdown(d, "2026-W48")
    assert "### Delivery metrics (2026-W48)" in md
    assert md.index("Delivery metrics") < md.index("## Needs you")
    d["metrics_digest"] = None
    assert "Delivery metrics" not in sotu.to_markdown(d, "2026-W48")


def test_empty_but_valid_context_is_not_a_failure(monkeypatch):
    _ctx(monkeypatch, {})
    assert sotu.vigil_context() == {}
    assert sotu.vigil_tiers() == {}
    assert sotu.vigil_metrics_digest() is None


def test_repo_health_is_unknown_when_visibility_cannot_be_checked(monkeypatch, tmp_path):
    found = [{"repository": {"name": "fire", "nameWithOwner": "o/fire"}, "number": 1, "url": "u", "title": "t"}]
    monkeypatch.setattr(sotu_routines, "gh_json", lambda args: found if args[0] == "search" else None)
    assert sotu.repo_health_counts(["fire"]) is None
    out = sotu.auto_routines(["fire"], tmp_path)
    row = {r["name"]: r for r in out["routines"]}["repo-health issues"]
    assert row["status"] == "unknown"
    assert out["repo_health_issues"] is None and out["repo_health_issue_links"] == []


def test_repo_health_leaves_out_private_repos(monkeypatch):
    def issue(name, n):
        return {"repository": {"name": name, "nameWithOwner": f"o/{name}"}, "number": n,
                "url": f"https://github.com/o/{name}/issues/{n}", "title": f"title {name}"}

    def fake(args):
        if args[0] == "search":
            found = [issue("open", 1), issue("secret", 2), issue("untracked", 3)]
            return found if args[args.index("--owner") + 1] == sotu.HEALTH_OWNERS[0] else []
        return {"o/open": {"visibility": "PUBLIC"}, "o/secret": {"visibility": "PUBLIC"},
                "o/untracked": {"visibility": "PRIVATE"}}[args[2]]

    monkeypatch.setattr(sotu_routines, "gh_json", fake)
    counts, links = sotu.repo_health_counts(["open", "secret", "quiet"], {"secret", "o/secret"})
    assert counts == {"open": 1, "quiet": 0}
    assert [x["repo"] for x in links] == ["open"]


def test_findings_naming_a_private_repo_are_left_out():
    rows = [{"id": "a", "repo": "secret", "finding": "x"},
            {"id": "b", "repo": "secret, open", "finding": "x"},
            {"id": "c", "repo": "open", "finding": "same bug as Secret #4"},
            {"id": "d", "repo": "open", "finding": "x", "link": "https://github.com/o/secret/pull/1"},
            {"id": "e", "repo": "open", "finding": "secretive-name is fine"}]
    assert [r["id"] for r in sotu.public_findings(rows, {"secret", "o/secret"})] == ["e"]
    assert sotu.public_lines("open ok\nsecret 3 PRs", {"secret"}) == "open ok"
    assert sotu.public_lines(None, {"secret"}) is None


def test_removed_private_findings_do_not_return_as_closed():
    prev = {"generated_at": "t", "needs_you": [{"kind": "ledger", "repo": "secret", "finding": "hidden"},
                                               {"kind": "ledger", "repo": "open", "finding": "shown"}]}
    cur = {"needs_you": [{"kind": "ledger", "repo": "open", "finding": "shown"}]}
    delta = sotu.compute_delta(sotu.public_baseline(prev, {"secret"}), cur)
    assert delta["needs_you"] == {"new": [], "closed": []}
    assert sotu.public_baseline(None, {"secret"}) is None


def test_local_tasks_no_clone_no_vault(tmp_path):
    # No local clone and no vault mirror
    stash_root = tmp_path / "stash"
    stash_root.mkdir()
    old_stash = sotu_tasks.STASH
    sotu_tasks.STASH = stash_root
    try:
        result, missing = sotu.local_tasks([{"repo": "fire", "path": "/absent/fire"}])
        assert result == []
        assert missing == ["fire"]
    finally:
        sotu_tasks.STASH = old_stash


def test_local_tasks_vault_mirror_exists(tmp_path):
    # No local clone but vault mirror exists
    stash_root = tmp_path / "stash"
    stash_root.mkdir()
    (stash_root / "agent" / "repos" / "fire").mkdir(parents=True)
    (stash_root / "agent" / "repos" / "fire" / "TASKS.md").write_text("## P1\n- [ ] Task one\n  - Acceptance Criteria: passes", encoding="utf-8")
    old_stash = sotu_tasks.STASH
    sotu_tasks.STASH = stash_root
    try:
        result, missing = sotu.local_tasks([{"repo": "fire", "path": "/absent/fire"}])
        assert len(result) == 1
        assert missing == []
        assert result[0]["repo"] == "fire"
        assert result[0]["ref"] == "vault:TASKS.md:2"
        assert result[0]["criteria"] == "passes"
    finally:
        sotu_tasks.STASH = old_stash


def test_local_tasks_local_clone_preferred(tmp_path):
    # Local clone exists and is preferred
    stash_root = tmp_path / "stash"
    stash_root.mkdir()
    (stash_root / "agent" / "repos" / "fire").mkdir(parents=True)
    (stash_root / "agent" / "repos" / "fire" / "TASKS.md").write_text("## P9\n- [ ] Vault task", encoding="utf-8")
    old_stash = sotu_tasks.STASH
    sotu_tasks.STASH = stash_root
    old_git_show = sotu_tasks.git_show
    try:
        sotu_tasks.git_show = lambda path, rel: "## P2\n- [ ] Doc task"
        result, missing = sotu.local_tasks([{"repo": "fire", "path": "/valid/clone"}])
        assert len(result) == 1
        assert missing == []
        assert result[0]["repo"] == "fire"
        assert result[0]["ref"] == "TASKS.md:2"
    finally:
        sotu_tasks.STASH = old_stash
        sotu_tasks.git_show = old_git_show


def test_local_tasks_stale_clone_vault_fallback(tmp_path):
    # Local clone exists but is stale (no content), vault mirror has content
    stash_root = tmp_path / "stash"
    stash_root.mkdir()
    (stash_root / "agent" / "repos" / "fire" / "docs").mkdir(parents=True)
    (stash_root / "agent" / "repos" / "fire" / "docs/TASKS.md").write_text("## P2\n- [ ] Doc task", encoding="utf-8")
    old_stash = sotu_tasks.STASH
    sotu_tasks.STASH = stash_root
    old_git_show = sotu_tasks.git_show
    try:
        sotu_tasks.git_show = lambda path, rel: None
        result, missing = sotu.local_tasks([{"repo": "fire", "path": "/stale/clone"}])
        assert len(result) == 1
        assert missing == []
        assert result[0]["repo"] == "fire"
        assert result[0]["ref"] == "vault:docs/TASKS.md:2"
    finally:
        sotu_tasks.STASH = old_stash
        sotu_tasks.git_show = old_git_show
