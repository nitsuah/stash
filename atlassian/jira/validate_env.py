"""Credential loading from the environment or a .env file."""

import os
import sys

# ---------------------------------------------------------------------------
# Credentials / .env
# ---------------------------------------------------------------------------

def _load_env_file(path: str) -> None:
    try:
        from dotenv import load_dotenv  # type: ignore
        load_dotenv(path, override=False)
        return
    except ImportError:
        pass
    with open(path) as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, val = line.partition("=")
            key = key.strip()
            val = val.strip().strip('"').strip("'")
            os.environ.setdefault(key, val)


def _require_env(name: str) -> str:
    val = os.environ.get(name, "").strip()
    if not val:
        print(f"ERROR: environment variable '{name}' is not set.", file=sys.stderr)
        print("Set JIRA_HOST, JIRA_EMAIL, and JIRA_TOKEN before running.", file=sys.stderr)
        sys.exit(1)
    return val
