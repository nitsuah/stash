"""Smoke tests for GitHub REST API examples using mocked HTTP responses."""

# ruff: noqa: E402

import importlib.util
import os
import sys

import pytest
import requests
import responses

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

# Load by path: service module named "examples", so avoid sys.modules clashes.
_spec = importlib.util.spec_from_file_location(
    "github_examples", os.path.join(HERE, "examples.py")
)
ex = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ex)

GitHubClient = ex.GitHubClient
BASE = "https://api.github.com"


@pytest.fixture
def client():
    return GitHubClient("ghp_test-token")


@pytest.fixture(autouse=True)
def mock_responses():
    with responses.RequestsMock() as rsps:
        yield rsps


def test_auth_header(mock_responses, client):
    mock_responses.add(responses.GET, f"{BASE}/user", json={"login": "testuser"})
    ex.get_authenticated_user(client)
    assert mock_responses.calls[0].request.headers["Authorization"] == "Bearer ghp_test-token"
    assert mock_responses.calls[0].request.headers["Accept"] == "application/vnd.github+json"


def test_list_repos(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/user/repos", json=[
        {"full_name": "owner/repo1", "language": "Python", "stargazers_count": 42},
        {"full_name": "owner/repo2", "language": "JavaScript", "stargazers_count": 10},
    ])
    repos = ex.list_repos(client)
    assert len(repos) == 2
    assert repos[0]["full_name"] == "owner/repo1"
    out = capsys.readouterr().out
    assert "owner/repo1" in out
    assert "Python" in out


def test_get_repo(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/repos/owner/repo", json={
        "full_name": "owner/repo",
        "description": "Test repo",
        "stargazers_count": 100,
        "forks_count": 20,
        "open_issues_count": 5,
        "default_branch": "main",
        "language": "Python",
    })
    repo = ex.get_repo(client, "owner/repo")
    assert repo["full_name"] == "owner/repo"
    assert repo["description"] == "Test repo"
    out = capsys.readouterr().out
    assert "Test repo" in out
    assert "100" in out


def test_list_branches(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/repos/owner/repo/branches", json=[
        {"name": "main", "commit": {"sha": "abc123"}, "protected": True},
        {"name": "develop", "commit": {"sha": "def456"}, "protected": False},
    ])
    branches = ex.list_branches(client, "owner/repo")
    assert len(branches) == 2
    assert branches[0]["name"] == "main"
    out = capsys.readouterr().out
    assert "main" in out


def test_list_commits(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/repos/owner/repo/commits", json=[
        {"sha": "abc1234567", "commit": {"author": {"name": "Alice"}, "message": "Fix bug\n\nDetails"}},
        {"sha": "def4567890", "commit": {"author": {"name": "Bob"}, "message": "Add feature"}},
    ])
    commits = ex.list_commits(client, "owner/repo")
    assert len(commits) == 2
    assert commits[0]["sha"] == "abc1234567"
    out = capsys.readouterr().out
    assert "Alice" in out


def test_list_issues(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/repos/owner/repo/issues", json=[
        {"number": 1, "title": "Bug", "state": "open", "user": {"login": "user1"}, "labels": [{"name": "bug"}], "comments": 0, "created_at": "2026-01-01T00:00:00Z"},
        {"number": 2, "title": "Feature", "state": "closed", "user": {"login": "user2"}, "labels": [], "comments": 2, "created_at": "2026-01-02T00:00:00Z"},
    ])
    issues = ex.list_issues(client, "owner/repo")
    assert len(issues) == 2
    assert issues[0]["number"] == 1
    out = capsys.readouterr().out
    assert "Bug" in out


def test_get_issue(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/repos/owner/repo/issues/1", json={
        "number": 1, "title": "Test Issue", "state": "open",
        "user": {"login": "user1"}, "comments": 3, "created_at": "2026-01-01T00:00:00Z"
    })
    issue = ex.get_issue(client, "owner/repo", 1)
    assert issue["number"] == 1
    assert issue["title"] == "Test Issue"
    out = capsys.readouterr().out
    assert "Test Issue" in out


def test_create_issue(mock_responses, client):
    mock_responses.add(responses.POST, f"{BASE}/repos/owner/repo/issues", json={
        "number": 3, "title": "New issue", "state": "open"
    })
    issue = ex.create_issue(client, "owner/repo", "New issue", "body")
    assert issue["number"] == 3
    assert b'"title": "New issue"' in mock_responses.calls[0].request.body


def test_update_issue(mock_responses, client):
    mock_responses.add(responses.PATCH, f"{BASE}/repos/owner/repo/issues/1", json={
        "number": 1, "title": "Updated", "state": "closed"
    })
    issue = ex.update_issue(client, "owner/repo", 1, state="closed")
    assert issue["state"] == "closed"
    assert b'"state": "closed"' in mock_responses.calls[0].request.body


def test_add_issue_comment(mock_responses, client):
    mock_responses.add(responses.POST, f"{BASE}/repos/owner/repo/issues/1/comments", json={
        "id": 100, "body": "Test comment"
    })
    comment = ex.add_issue_comment(client, "owner/repo", 1, "Test comment")
    assert comment["body"] == "Test comment"


def test_list_pull_requests(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/repos/owner/repo/pulls", json=[
        {"number": 10, "title": "PR 1", "state": "open", "draft": False, "head": {"ref": "feature"}, "base": {"ref": "main"}},
    ])
    prs = ex.list_pull_requests(client, "owner/repo")
    assert len(prs) == 1
    assert prs[0]["number"] == 10
    out = capsys.readouterr().out
    assert "PR 1" in out


def test_get_pull_request(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/repos/owner/repo/pulls/10", json={
        "number": 10, "title": "PR 1", "state": "open", "mergeable": True,
        "head": {"ref": "feature"}, "base": {"ref": "main"},
        "additions": 50, "deletions": 10
    })
    pr = ex.get_pull_request(client, "owner/repo", 10)
    assert pr["number"] == 10
    assert pr["state"] == "open"
    out = capsys.readouterr().out
    assert "PR 1" in out


def test_list_pr_reviews(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/repos/owner/repo/pulls/10/reviews", json=[
        {"user": {"login": "reviewer1"}, "state": "APPROVED"},
        {"user": {"login": "reviewer2"}, "state": "CHANGES_REQUESTED"},
    ])
    reviews = ex.list_pr_reviews(client, "owner/repo", 10)
    assert len(reviews) == 2
    assert reviews[0]["state"] == "APPROVED"
    out = capsys.readouterr().out
    assert "reviewer1" in out


def test_list_releases(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/repos/owner/repo/releases", json=[
        {"tag_name": "v1.0.0", "name": "Release 1", "prerelease": False},
        {"tag_name": "v1.1.0-beta", "name": "Beta", "prerelease": True},
    ])
    releases = ex.list_releases(client, "owner/repo")
    assert len(releases) == 2
    assert releases[0]["tag_name"] == "v1.0.0"
    out = capsys.readouterr().out
    assert "v1.0.0" in out


def test_list_contributors(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/repos/owner/repo/contributors", json=[
        {"login": "alice", "contributions": 100},
        {"login": "bob", "contributions": 50},
    ])
    contribs = ex.list_contributors(client, "owner/repo")
    assert len(contribs) == 2
    assert contribs[0]["login"] == "alice"
    out = capsys.readouterr().out
    assert "alice" in out


def test_list_workflows(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/repos/owner/repo/actions/workflows", json={
        "workflows": [
            {"id": 1, "name": "CI", "state": "active", "path": ".github/workflows/ci.yml"},
            {"id": 2, "name": "Deploy", "state": "disabled", "path": ".github/workflows/deploy.yml"},
        ]
    })
    workflows = ex.list_workflows(client, "owner/repo")
    assert len(workflows) == 2
    assert workflows[0]["name"] == "CI"
    out = capsys.readouterr().out
    assert "CI" in out


def test_list_workflow_runs(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/repos/owner/repo/actions/runs", json={
        "workflow_runs": [
            {"run_number": 5, "status": "completed", "conclusion": "success", "name": "CI", "head_branch": "main"},
            {"run_number": 4, "status": "completed", "conclusion": "failure", "name": "CI", "head_branch": "feature"},
        ]
    })
    runs = ex.list_workflow_runs(client, "owner/repo")
    assert len(runs) == 2
    assert runs[0]["run_number"] == 5
    out = capsys.readouterr().out
    assert "success" in out


def test_get_workflow_run(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/repos/owner/repo/actions/runs/5", json={
        "run_number": 5, "name": "CI", "status": "completed", "conclusion": "success",
        "head_branch": "main", "head_sha": "abc1234567890", "run_started_at": "2026-01-01T12:00:00Z"
    })
    run = ex.get_workflow_run(client, "owner/repo", 5)
    assert run["run_number"] == 5
    assert run["conclusion"] == "success"
    out = capsys.readouterr().out
    assert "CI" in out


def test_trigger_workflow(mock_responses, client):
    mock_responses.add(responses.POST, f"{BASE}/repos/owner/repo/actions/workflows/ci.yml/dispatches", status=204)
    ex.trigger_workflow(client, "owner/repo", "ci.yml", "main")
    assert mock_responses.calls[0].request.method == "POST"


def test_list_repo_webhooks(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/repos/owner/repo/hooks", json=[
        {"id": 1, "name": "web", "active": True, "config": {"url": "https://example.com/hook"}, "events": ["push"]},
        {"id": 2, "name": "web", "active": False, "config": {"url": "https://example.com/hook2"}, "events": ["pull_request"]},
    ])
    hooks = ex.list_repo_webhooks(client, "owner/repo")
    assert len(hooks) == 2
    assert hooks[0]["id"] == 1
    out = capsys.readouterr().out
    assert "push" in out


def test_get_org(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/orgs/testorg", json={
        "login": "testorg", "name": "Test Org", "public_repos": 10, "members_count": 5
    })
    org = ex.get_org(client, "testorg")
    assert org["login"] == "testorg"
    out = capsys.readouterr().out
    assert "Test Org" in out


def test_list_org_members(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/orgs/testorg/members", json=[
        {"login": "member1"}, {"login": "member2"},
    ])
    members = ex.list_org_members(client, "testorg")
    assert len(members) == 2
    assert members[0]["login"] == "member1"
    out = capsys.readouterr().out
    assert "member1" in out


def test_list_org_teams(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/orgs/testorg/teams", json=[
        {"slug": "team1", "members_count": 3},
        {"slug": "team2", "members_count": 5},
    ])
    teams = ex.list_org_teams(client, "testorg")
    assert len(teams) == 2
    assert teams[0]["slug"] == "team1"
    out = capsys.readouterr().out
    assert "team1" in out


def test_http_error_raises(mock_responses, client):
    mock_responses.add(responses.GET, f"{BASE}/repos/owner/nope", json={"message": "Not Found"}, status=404)
    with pytest.raises(requests.HTTPError):
        ex.get_repo(client, "owner/nope")

