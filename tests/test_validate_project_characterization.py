"""Characterization tests for atlassian/jira/validate_project.py, recorded before it was split.

Jira is faked: `requests.get/post/delete` are replaced by an in-memory project, and the one
subprocess test talks to a fake server on 127.0.0.1. Each scenario hashes the full trace (every
request with its headers and body, every sleep, all console output and the report file).
Set CHARACTERIZE_DUMP=<dir> to write the traces out when a hash differs.
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest
import requests

from atlassian.jira import validate_project as vp

# The validator picks its status symbols from sys.stdout's encoding at import time, so an
# ASCII terminal (PYTHONIOENCODING=ascii pytest -s) would record "P"/"F" instead of the
# UTF-8 glyphs the golden traces were hashed with. Pin the glyphs the golden traces use.
for _mod in list(sys.modules.values()):
    _symbols = getattr(_mod, "SYMBOL", None)
    if isinstance(_symbols, dict) and getattr(_mod, "__name__", "").endswith("validate_models"):
        _symbols.update({vp.Status.PASS: "\u2713", vp.Status.FAIL: "\u2717"})

JIRA_DIR = Path(__file__).resolve().parents[1] / "atlassian" / "jira"
HOST = "https://fake.atlassian.invalid/"

ALL_TYPES = ["Story", "Accounts Payable", "Task", "Sub-task"]
ALL_STATUSES = ["To Do", "New", "In Progress", "Blocked", "In Testing", "Approved", "Denied",
                "Reopened", "Done"]


class Response:
    def __init__(self, status_code, data=None):
        self.status_code = status_code
        self._data = data
        self.text = json.dumps(data) if data is not None else ""

    def json(self):
        return self._data

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(f"HTTP {self.status_code}")


class FakeJira:
    """Enough of a Jira project to drive every suite. `flags` switch behaviours off or break them."""

    def __init__(self, *flags):
        self.flags = set(flags)
        self.issues = {}
        self.log = []
        self.counter = 0

    def request(self, method, url, headers=None, params=None, json=None):
        self.log.append([method, url, headers, params, json])
        path = url.split(".invalid", 1)[1]
        return getattr(self, f"_{method}")(path, json)

    def _get(self, path, _body):
        bad = "misconfigured" in self.flags
        if m := re.fullmatch(r"/rest/api/3/project/(\w+)", path):
            if "no_project" in self.flags:
                return Response(404, {})
            types = ALL_TYPES[:1] if bad else ALL_TYPES
            return Response(200, {"name": f"Project {m[1]}", "issueTypes": [{"name": n} for n in types]})
        if path.endswith("/statuses"):
            names = ["To Do", "Done"] if bad else ALL_STATUSES
            return Response(200, [{"name": t, "statuses": [{"name": n} for n in names]}
                                  for t in ALL_TYPES])
        if path == "/rest/api/3/resolution":
            names = ["Done"] if bad else ["Approved", "Denied", "Done", "Won't Do", "Duplicate"]
            return Response(200, [{"name": n} for n in names])
        if path == "/rest/api/3/field":
            if "no_fields" in self.flags:
                return Response(200, [])
            kind = "string" if bad else "number"
            return Response(200, [
                {"name": "Payment Amount", "id": "cf_amount", "schema": {"type": kind}},
                {"name": "Payment Approval Date", "id": "cf_approved", "schema": {"type": "date"}},
                {"name": "Payment Denied Date", "id": "cf_denied"},
            ])
        if m := re.fullmatch(r"/rest/api/3/issue/([\w-]+)/transitions", path):
            if "no_transitions" in self.flags:
                return Response(200, {"transitions": []})
            return Response(200, {"transitions": [
                {"id": str(i), "to": {"name": n}} for i, n in enumerate(ALL_STATUSES)]})
        key = path.rsplit("/", 1)[1]
        if key == "PARENT-1":
            if "no_roi" in self.flags:
                return Response(404, {})
            return Response(200, {"fields": {"summary": "ROI parent " + "x" * 80}})
        issue = self.issues[key]
        return Response(200, {"fields": dict(issue["fields"], status={"name": issue["status"]})})

    def _post(self, path, body):
        if path == "/rest/api/3/issue":
            fields = body["fields"]
            kind = fields["issuetype"]["name"]
            if "create_fails" in self.flags or (
                    "subtask_create_fails" in self.flags and kind == "Sub-task"):
                return Response(400, {"errors": "nope " + "y" * 400})
            self.counter += 1
            key = f"T-{self.counter}"
            self.issues[key] = {"type": kind, "status": "New", "fields": {"resolution": None},
                                "parent": (fields.get("parent") or {}).get("key")}
            return Response(201, {"key": key})
        key = path.split("/")[5]
        issue = self.issues[key]
        automated = "misconfigured" not in self.flags
        if path.endswith("/comment"):
            text = body["body"]["content"][0]["content"][0]["text"]
            if automated and "Reopening for validation" in text:
                issue["status"], issue["fields"]["resolution"] = "Reopened", None
            return Response(201, {"id": "1"})
        target = ALL_STATUSES[int(body["transition"]["id"])]
        resolution = (body.get("fields") or {}).get("resolution")
        if target == "Done" and automated:
            if issue["type"] == "Story" and not resolution:
                return Response(400, {"errorMessages": ["resolution required"]})
            if any(i["parent"] == key and i["status"] != "Done" for i in self.issues.values()):
                return Response(400, {"errorMessages": ["open sub-tasks"]})
        issue["status"] = target
        if target in ("Done", "Approved", "Denied"):
            if resolution:
                issue["fields"]["resolution"] = resolution
            elif automated:
                issue["fields"]["resolution"] = {"name": target}
        else:
            issue["fields"]["resolution"] = None
        if automated and target == "Approved":
            issue["fields"]["cf_approved"] = "2026-01-01"
        if automated and target == "Denied":
            issue["fields"]["cf_denied"] = "2026-01-02"
        if target == "Done":
            if "epic_link" in self.flags:
                issue["fields"]["customfield_10014"] = "PARENT-1"
            elif "no_parent_field" not in self.flags:
                issue["fields"]["parent"] = {"key": "PARENT-1" if automated else "OTHER-9"}
        return Response(204)

    def _delete(self, path, _body):
        return Response(400 if "delete_fails" in self.flags else 204)


SCENARIOS = {
    "happy": ((), []),
    "misconfigured": (("misconfigured",), []),
    "create_fails": (("create_fails",), []),
    "subtask_create_fails": (("subtask_create_fails", "epic_link"), []),
    "no_transitions": (("no_transitions", "delete_fails", "no_parent_field"), []),
    "no_fields_no_roi": (("no_fields", "no_roi"), []),
    "skip_lifecycle": ((), ["--skip-lifecycle"]),
    "structural_no_project": (("no_project",), ["--skip-lifecycle"]),
}

# sha256 of each trace, recorded from the unsplit validate_project.py (fc4649e).
GOLDEN = {
    "happy": "4e5adad3fc041b20713b2157c7b96bb06dd74db9df11d69c8ac198c60978af10",
    "misconfigured": "b9866467954b4b02ade6c3e8495f4270af58b1fcde2b8e4fbc1f499d38b3f23c",
    "create_fails": "1755eee13bd46528b9d6de2404518cb83f2352db1c65f25470120e08808d460c",
    "subtask_create_fails": "0cfd7bc344196f1e7c145c3b4ae086c531d286369b1ae9e7b8caa48c03b8f4da",
    "no_transitions": "3170257be05f16c2c7b9951f127ced5afe96285b0500ecf08e83ec01596b6067",
    "no_fields_no_roi": "847134a217686ca31f2bdab6d43fc1b2ff546303be7cb1d4689a41a44ed1fd46",
    "skip_lifecycle": "08a1f2109ddf45b17e9fd6bd8ee4488ea4a1790929e5538f70f4ef4dee2aace4",
    "structural_no_project": "a6a7765d0b3e98a83decb0bb5b5cbaeda0526b985b6805c8ee2df74e8ff46005",
    "help": "bc41b22d76d101fffe43f0f56d0615d476588c3e07d9a921382c7b25e8d70258",
}


def _check(name, trace):
    text = json.dumps(trace, indent=1, ensure_ascii=False, sort_keys=True)
    digest = hashlib.sha256(text.encode()).hexdigest()
    dump = os.environ.get("CHARACTERIZE_DUMP")
    if dump:
        Path(dump).mkdir(parents=True, exist_ok=True)
        Path(dump, f"{name}.json").write_text(text, encoding="utf-8")
        print(f"GOLDEN {name} {digest}")
    assert digest == GOLDEN.get(name), f"{name} changed (set CHARACTERIZE_DUMP to compare traces)"


@pytest.mark.parametrize("name", list(SCENARIOS))
def test_full_run_is_unchanged(name, monkeypatch, tmp_path, capsys):
    flags, extra = SCENARIOS[name]
    fake = FakeJira(*flags)
    sleeps = []
    for method in ("get", "post", "put", "delete"):
        monkeypatch.setattr(requests, method,
                            lambda url, _m=method, **kw: fake.request(_m, url, **kw))
    monkeypatch.setattr(time, "sleep", sleeps.append)
    vp._cache.clear()
    env_file = tmp_path / "test.env"
    env_file.write_text("", encoding="utf-8")
    monkeypatch.setenv("JIRA_HOST", HOST)
    monkeypatch.setenv("JIRA_EMAIL", "someone@example.invalid")
    monkeypatch.setenv("JIRA_TOKEN", "fake-token")
    reports = tmp_path / "reports"
    reports.mkdir()
    monkeypatch.setattr(os, "makedirs", lambda *a, **k: None)  # keep atlassian/logs/ untouched
    monkeypatch.setattr(sys, "argv", ["validate_project.py", "--project", "demo", "--env-file",
                                      str(env_file), "--report-dir", str(reports), *extra])
    try:
        outcome = vp.main()
    except Exception as exc:  # a raise is behaviour too
        outcome = f"{type(exc).__name__}: {exc}"
    finally:
        vp._cache.clear()

    def scrub(text):
        return re.sub(r"\d{8}T\d{6}Z", "<TS>", text.replace(str(reports) + os.sep, "<REPORTS>/"))

    _check(name, {
        "outcome": outcome, "requests": fake.log, "sleeps": sleeps,
        "stdout": scrub(capsys.readouterr().out),
        "reports": [scrub(p.read_text(encoding="utf-8")) for p in sorted(reports.iterdir())],
    })


def test_env_file_fallback_parser(monkeypatch, tmp_path):
    monkeypatch.setitem(sys.modules, "dotenv", None)  # force the built-in parser
    monkeypatch.setattr(os, "environ", {"KEPT": "original"})
    env = tmp_path / ".env"
    env.write_text("# c\n\nA=1\n B = \"two\" \nC='three'\nnoequals\nKEPT=new\nD=a=b\n", encoding="utf-8")
    vp._load_env_file(str(env))
    assert os.environ == {"KEPT": "original", "A": "1", "B": "two", "C": "three", "D": "a=b"}


def test_require_env_missing(monkeypatch, capsys):
    monkeypatch.setenv("JIRA_TOKEN", "   ")
    with pytest.raises(SystemExit) as exc:
        vp._require_env("JIRA_TOKEN")
    assert exc.value.code == 1
    assert capsys.readouterr().err == (
        "ERROR: environment variable 'JIRA_TOKEN' is not set.\n"
        "Set JIRA_HOST, JIRA_EMAIL, and JIRA_TOKEN before running.\n")


def test_client_builds_basic_auth_header():
    client = vp.JiraClient("https://x.invalid///", "a@b.invalid", "t")
    assert client.base == "https://x.invalid"
    assert client.headers == {"Authorization": "Basic YUBiLmludmFsaWQ6dA==",
                              "Content-Type": "application/json", "Accept": "application/json"}


@pytest.mark.parametrize("env_dir", ["jira", "."])
def test_script_entry_point_finds_env_file_and_log_dir(tmp_path, env_dir):
    """Run the file by path: sibling imports, the default .env search and atlassian/logs/."""
    atlassian = tmp_path / "atlassian"
    shutil.copytree(JIRA_DIR, atlassian / "jira",
                    ignore=shutil.ignore_patterns(".env", "__pycache__"))
    fake = FakeJira()

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            res = fake.request("get", "http://h.invalid" + self.path)
            self.send_response(res.status_code)
            self.end_headers()
            self.wfile.write(res.text.encode())

        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        (atlassian / env_dir / ".env").write_text(
            f"JIRA_HOST=http://127.0.0.1:{server.server_port}\nJIRA_EMAIL=a@b.invalid\n"
            "JIRA_TOKEN=fake\n", encoding="utf-8")
        env = {k: v for k, v in os.environ.items() if not k.startswith("JIRA_")}
        env.update(NO_PROXY="*", no_proxy="*")
        run = subprocess.run(
            [sys.executable, str(atlassian / "jira" / "validate_project.py"),
             "--project", "demo", "--skip-lifecycle"],
            capture_output=True, text=True, encoding="utf-8", env=env, cwd=tmp_path, timeout=60)
    finally:
        server.shutdown()
        server.server_close()
    assert run.returncode == 0, run.stdout + run.stderr
    assert "Project: DEMO" in run.stdout
    assert len(list((atlassian / "logs").glob("validator_DEMO_*.log"))) == 1


@pytest.mark.skipif(sys.version_info[:2] != (3, 11), reason="argparse wording varies; CI runs 3.11")
def test_help_text_is_unchanged():
    env = dict(os.environ, COLUMNS="100", LC_ALL="C")
    env.pop("LANGUAGE", None)
    run = subprocess.run([sys.executable, str(JIRA_DIR / "validate_project.py"), "--help"],
                         capture_output=True, text=True, encoding="utf-8", env=env, timeout=60)
    assert run.returncode == 0
    _check("help", {"stdout": run.stdout})
