"""End-to-end characterization of sotu.py, recorded before it was split into sotu_lib/.

Runs the script by path inside a throwaway stash tree: real local git repos as the tracked repos,
a fake `gh` on PATH, and a fake vigil (urlopen is replaced in the child). No network.
Each run hashes stdout, stderr, every gh call and every file written.
Set CHARACTERIZE_DUMP=<dir> to write the traces out when a hash differs.
"""
import datetime as dt
import hashlib
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
pytestmark = pytest.mark.skipif(
    sys.platform == "win32" or not shutil.which("git"), reason="needs git and an executable fake gh")

SCOPE = """# Scope
## Tracked (active audit/automation scope)
| Repo | Tier | Local path | GitHub URL | Visibility |
|---|---|---|---|---|
| stash | T1 | `{code}/stash` | https://github.com/o/stash | public |
| app | T2 | `{code}/app` | https://github.com/o/app | public |
| hidden | T1 | `{code}/hidden` | https://github.com/o/hidden | **private** |
| mirrored | T2 | `{code}/absent` | https://github.com/o/mirrored | public |
| nofile | T1 | `{code}/nofile` | https://github.com/o/nofile | public |
| minor | T3 | `{code}/minor` | https://github.com/o/minor | public |

## Not tracked
"""

TASKS = {
    "stash": """## In Progress
- [/] **Add PMO audit report for all repos** [P1]
  - Acceptance Criteria: `agent/scripts/sotu.py` writes it, see `missing/file.md`
## P2
- [ ] README best practice across every repo
- [ ] Portfolio routine checks
- [ ] Manual step: rotate the signing certificate [P1]
""",
    "app": """## P0
- [ ] Fix retry logic in webhook client
  - Owner: austin
## P1
- [ ] Parked thing (2027-Q1)
- [ ] Blocked thing
  - Blocked on: vendor
- [ ] Ship dashboard filters
## Todo
- [ ] unprioritized chore
- [x] done already
""",
    "hidden": """## P1
- [ ] Quietly migrate billing tables
  - Owner: human
  - Acceptance Criteria: secret detail
""",
    "minor": "## P3\n- [ ] Minor polish\n",
}

LEDGER = """| ID | First | Last | Seen | Src | Repo | Finding | Class | Status | Link |
|---|---|---|---|---|---|---|---|---|---|
| F-1 | 2020-01-01 | 2020-02-01 | 4 | a | app | stale webhook retry finding | human | open | x |
| F-2 | 2020-01-01 | 2020-02-01 | 1 | a | cloud routines | cross-cutting thing | agent | blocked | y |
| F-3 | 2020-01-01 | 2020-02-01 | 1 | a | app | same bug as hidden repo | agent | open | z |
| F-4 | 2020-01-01 | 2020-02-01 | 1 | a | minor | out of scope row | agent | pr-open | z |
| F-5 | 2020-01-01 | 2020-02-01 | 1 | a | app | closed row | agent | done | z |
"""

FAKE_GH = '''import json, sys
a = sys.argv[1:]
with open({log!r}, "a") as fh:
    fh.write(json.dumps(a) + "\\n")
def out(x):
    print(json.dumps(x))
    sys.exit(0)
if a[:2] == ["run", "list"]:
    out([{{"conclusion": "failure", "status": "completed", "createdAt": "2026-01-05T00:00:00Z"}}])
if a[:2] == ["repo", "view"]:
    out({{"visibility": "PRIVATE" if a[2].endswith("hidden") else "PUBLIC"}})
if a[:2] == ["search", "issues"]:
    if a[a.index("--owner") + 1] != "nitsuah":
        out([])
    out([{{"repository": {{"name": n, "nameWithOwner": "o/" + n}}, "number": i, "url": "https://x/" + n, "title": "t"}}
         for i, n in enumerate(["app", "hidden", "app"], 1)])
if a[:2] == ["pr", "list"]:
    out([{{"number": 11, "title": "fix: retry logic webhook client", "body": "audit report repos",
          "mergedAt": "2999-01-01T00:00:00Z"}}])
sys.stderr.write("gh: Not Found (HTTP 404)")
sys.exit(1)
'''

# Loaded by the child interpreter only: no request can leave the machine.
SITECUSTOMIZE = '''
import io, json, os, urllib.request

def fake_urlopen(req, timeout=None):
    if os.environ.get("FAKE_VIGIL_DOWN"):
        raise OSError("down")
    if req.full_url.endswith("/context"):
        data = {"repos": [{"name": "stash", "tier": "T1"}, {"name": "app", "tier": "Tier 1"},
                          {"name": "hidden", "tier": "2"}, {"name": "mirrored", "tier": "2"},
                          {"name": "nofile", "tier": "1"}],
                "metrics": {"digest": "### Delivery metrics\\n\\napp closed 7\\nhidden closed 2"}}
    else:
        rollup = {"tasks": [{"full_name": "o/app", "title": "**Vigil task**", "priority": "P1", "status": "todo"},
                            {"full_name": "o/hidden", "title": "Vigil secret", "priority": "P0",
                             "status": "on hold", "owner": "you", "section": "s"}]}
        data = {"result": {"content": [{"text": json.dumps(rollup)}]}}
    return io.BytesIO(json.dumps(data).encode())

urllib.request.urlopen = fake_urlopen

# One fixed clock for every child run, so the ISO week, timestamps and the
# verification cutoff do not depend on when the test happens to run.
import datetime as _dt

FIXED = _dt.datetime(2026, 12, 9, 12, 0, tzinfo=_dt.timezone.utc)


class _FixedDate(_dt.date):
    @classmethod
    def today(cls):
        return cls(FIXED.year, FIXED.month, FIXED.day)


class _FixedDateTime(_dt.datetime):
    @classmethod
    def now(cls, tz=None):
        fixed = FIXED if tz is not None else FIXED.replace(tzinfo=None)
        return cls(fixed.year, fixed.month, fixed.day, fixed.hour, fixed.minute,
                   fixed.second, fixed.microsecond, tzinfo=fixed.tzinfo)


_dt.date = _FixedDate
_dt.datetime = _FixedDateTime
'''

RUNS = [
    ("first_vigil", ["--verify-hints"], {"VIGIL_MCP_KEY": "fake"}),
    ("second_no_vigil", ["--verify-hints", "--no-vigil"], {}),
    ("vigil_tasks", ["--vigil-tasks", "--routines", "none"], {"VIGIL_MCP_KEY": "fake"}),
    ("vigil_down_all_tiers", ["--all-tiers", "--no-fetch", "--routines", "{routines}"],
     {"VIGIL_MCP_KEY": "fake", "FAKE_VIGIL_DOWN": "1"}),
]

# sha256 of each trace, recorded from the unsplit sotu.py (fc4649e).
GOLDEN = {
    "first_vigil": "d50408c7ef9811cfd37883aa4d575418991d703950e0981d119e4a7795bb7049",
    "second_no_vigil": "de73340fdaf44f1383f9e767f0c4b632cf5f6195feba66b8a6db95af4570919a",
    "vigil_tasks": "d67dc1bfdcc19cd8769ca7ced913a46de0a351fb5c648b0c6447041451b750c9",
    "vigil_down_all_tiers": "8e1bc6c5cb955df0975885514d2d463bfc278e449fe82a9d8905eee5e792df50",
    "help": "f05dba9f273f9a33cb558e9f2f7e5a8fdcf2d792e672995e364a4c08b84d55a6",
}


def _clean_git_env():
    """Drop the caller's GIT_* selectors so fixture commands only touch the throwaway repos."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
    return env


def _git(cwd, *args):
    subprocess.run(["git", "-c", "user.email=t@example.invalid", "-c", "user.name=t",
                    "-c", "init.defaultBranch=main", "-c", "commit.gpgsign=false", *args],
                   cwd=cwd, check=True, capture_output=True, env=_clean_git_env())


def _build_tree(tmp: Path) -> dict:
    stash, code = tmp / "stash", tmp / "code"
    scripts = stash / "agent" / "scripts"
    scripts.mkdir(parents=True)
    shutil.copy(HERE / "sotu.py", scripts / "sotu.py")
    if (HERE / "sotu_lib").is_dir():
        shutil.copytree(HERE / "sotu_lib", scripts / "sotu_lib",
                        ignore=shutil.ignore_patterns("__pycache__"))
    (stash / "agent" / "projects").mkdir()
    (stash / "agent" / "projects" / "scope.md").write_text(SCOPE.format(code=code), encoding="utf-8")
    (stash / "agent" / "reports" / "sotu").mkdir(parents=True)
    (stash / "agent" / "reports" / "findings-ledger.md").write_text(LEDGER, encoding="utf-8")
    (stash / "agent" / "reports" / "sotu" / "priorities.json").write_text(json.dumps(
        {"initiatives": [{"repo": "app", "name": "a"}, {"repo": "hidden", "name": "b"},
                         {"repo": "minor", "name": "c"}], "top5": [{"name": "about hidden"}, {"name": "ok"}]}),
        encoding="utf-8")
    (stash / "agent" / "repos" / "mirrored" / "docs").mkdir(parents=True)
    (stash / "agent" / "repos" / "mirrored" / "docs" / "TASKS.md").write_text(
        "## P1\n- [ ] Mirror only task\n", encoding="utf-8")
    for name in ("stash", "app", "hidden", "nofile", "minor"):
        origin = tmp / "origins" / name
        origin.mkdir(parents=True)
        _git(origin, "init", "-q")
        if name in TASKS:
            (origin / "TASKS.md").write_text(TASKS[name], encoding="utf-8")
        else:
            (origin / "README.md").write_text("x\n", encoding="utf-8")
        _git(origin, "add", "-A")
        _git(origin, "commit", "-q", "-m", "init")
        _git(tmp, "clone", "-q", str(origin), str(code / name))
    bin_dir = tmp / "bin"
    bin_dir.mkdir()
    gh_impl = bin_dir / "gh_impl.py"
    gh_impl.write_text(FAKE_GH.format(log=str(tmp / "gh.log")), encoding="utf-8")
    gh = bin_dir / "gh"
    # A shell launcher keeps working when the interpreter path contains spaces.
    gh.write_text(f'#!/bin/sh\nexec {shlex.quote(sys.executable)} {shlex.quote(str(gh_impl))} "$@"\n',
                  encoding="utf-8")
    gh.chmod(0o755)
    (tmp / "site").mkdir()
    (tmp / "site" / "sitecustomize.py").write_text(SITECUSTOMIZE, encoding="utf-8")
    (tmp / "tasks" / "week-x").mkdir(parents=True)
    (tmp / "tasks" / "week-x" / "SKILL.md").write_text("---\nname: week-x\n---\n", encoding="utf-8")
    (tmp / "routines.json").write_text(json.dumps(
        {"routines": [{"name": "r", "note": "n"}], "quota": {"weekly": 5, "five_hour": 6}}), encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if not k.startswith(("VIGIL_", "GIT_", "SOTU_", "FAKE_"))}
    env.pop("LANGUAGE", None)
    env.update(PATH=f"{bin_dir}{os.pathsep}{env['PATH']}", PYTHONPATH=str(tmp / "site"), LC_ALL="C",
               SOTU_TASKS_DIR=str(tmp / "tasks"), HOME=str(tmp), PYTHONDONTWRITEBYTECODE="1",
               PYTHONIOENCODING="utf-8", COLUMNS="100")
    return env


FIXED_DAY = dt.date(2026, 12, 9)  # must match the clock frozen in SITECUSTOMIZE


def _scrub(text: str, tmp: Path) -> str:
    today = FIXED_DAY
    y, w, _ = today.isocalendar()
    text = text.replace(str(tmp), "<TMP>").replace(f"{y}-W{w:02d}", "<WEEK>")
    text = text.replace(today.isoformat() + "T", "<TODAY>T")
    text = re.sub(r"<TODAY>T\d\d:\d\d\+00:00", "<NOW>", text)
    text = text.replace(today.isoformat(), "<TODAY>")
    return text.replace((today - dt.timedelta(days=28)).isoformat(), "<TODAY-28>")


def _check(traces: dict):
    digests = {}
    for name, trace in traces.items():
        text = json.dumps(trace, indent=1, ensure_ascii=False, sort_keys=True)
        digests[name] = hashlib.sha256(text.encode()).hexdigest()
        dump = os.environ.get("CHARACTERIZE_DUMP")
        if dump:
            Path(dump, f"sotu-{name}.json").write_text(text, encoding="utf-8")
            print(f"GOLDEN {name} {digests[name]}")
    assert digests == {n: GOLDEN.get(n) for n in traces}, "set CHARACTERIZE_DUMP to compare traces"


def test_end_to_end_runs_are_unchanged(tmp_path):
    env = _build_tree(tmp_path)
    script = tmp_path / "stash" / "agent" / "scripts" / "sotu.py"
    out_dir = tmp_path / "stash" / "agent" / "reports" / "sotu"
    log = tmp_path / "gh.log"
    # Preflight: the fake gh must be the one that runs, or the no-network guarantee is gone.
    probe = subprocess.run(["gh", "repo", "view", "o/app"], capture_output=True, text=True,
                           encoding="utf-8", env=env, cwd=tmp_path, timeout=30)
    assert probe.returncode == 0 and json.loads(probe.stdout) == {"visibility": "PUBLIC"}, (
        "the fake gh did not run: " + probe.stdout + probe.stderr)
    traces = {}
    for name, args, extra in RUNS:
        log.write_text("", encoding="utf-8")
        args = [a.format(routines=tmp_path / "routines.json") for a in args]
        run = subprocess.run([sys.executable, str(script), *args], capture_output=True, text=True,
                             encoding="utf-8", env={**env, **extra}, cwd=tmp_path, timeout=120)
        assert run.returncode == 0, run.stderr
        files = {_scrub(p.name, tmp_path): _scrub(p.read_text(encoding="utf-8"), tmp_path)
                 for p in sorted(out_dir.iterdir())}
        traces[name] = {"stdout": _scrub(run.stdout, tmp_path), "stderr": _scrub(run.stderr, tmp_path),
                        "gh": _scrub(log.read_text(encoding="utf-8"), tmp_path).replace(
                            (dt.date.today() - dt.timedelta(days=28)).isoformat(), "<TODAY-28>"),
                        "files": files}
    _check(traces)


@pytest.mark.skipif(sys.version_info[:2] != (3, 11), reason="argparse wording varies; CI runs 3.11")
def test_help_text_is_unchanged(tmp_path):
    env = _build_tree(tmp_path)
    run = subprocess.run([sys.executable, str(tmp_path / "stash" / "agent" / "scripts" / "sotu.py"), "--help"],
                         capture_output=True, text=True, env=env, timeout=60)
    assert run.returncode == 0
    _check({"help": {"stdout": run.stdout}})


def test_importers_see_the_names_they_use():
    """check-tasks-format.py, prestep_common.py and visual_board.py load sotu three different ways."""
    code = (
        "import sys; sys.path.insert(0, sys.argv[1])\n"
        "import prestep_common as pc\n"
        "fmt = pc.load_script('check-tasks-format.py')\n"
        "assert fmt.sotu.subprocess.CalledProcessError and fmt.sotu.git and fmt.sotu.parse_tasks\n"
        "assert fmt.sotu.fetch_all and fmt.sotu.tracked_repos\n"
        "assert pc.tracked_repos()\n"
        "import visual_board as vb\n"
        "assert vb.OUT == vb.sotu.STASH / 'agent' / 'reports' / 'visual' / 'visual-board.json'\n"
        "print(vb.sotu.STASH)\n"
    )
    run = subprocess.run([sys.executable, "-c", code, str(HERE)], capture_output=True, text=True, timeout=60)
    assert run.returncode == 0, run.stderr
    assert Path(run.stdout.strip()) == HERE.parents[1]
