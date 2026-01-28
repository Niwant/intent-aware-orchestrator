import json
import os
import re
import sys

ALLOWED_PREFIXES = ("feat:", "fix:", "chore:", "docs:")
RELEASE_RE = re.compile(r"^v\d+\.\d+\.\d+$", re.IGNORECASE)

def fail(msg: str) -> None:
    print(f"❌ PR validation failed: {msg}")
    sys.exit(1)

def main() -> None:
    event_path = os.environ.get("GITHUB_EVENT_PATH")
    if not event_path or not os.path.exists(event_path):
        fail("GITHUB_EVENT_PATH not found. This script is meant to run in GitHub Actions.")

    with open(event_path, "r", encoding="utf-8") as f:
        payload = json.load(f)

    pr = payload.get("pull_request") or {}
    title = (pr.get("title") or "").strip()
    body = (pr.get("body") or "").strip()

    if not title:
        fail("PR title is missing.")

    lower = title.lower()
    if not lower.startswith(ALLOWED_PREFIXES):
        fail(f"PR title must start with one of: {', '.join(ALLOWED_PREFIXES)}")

    # Parse "Release:" line from body
    release_line = None
    for line in body.splitlines():
        if line.strip().lower().startswith("release:"):
            release_line = line
            break

    if not release_line:
        fail("Missing `Release:` field in PR description (from PR template).")

    release_value = release_line.split(":", 1)[1].strip()
    if not release_value:
        fail("`Release:` is empty. Use `vX.Y.Z` or `none`.")

    if release_value.lower() != "none" and not RELEASE_RE.match(release_value):
        fail("`Release:` must be `none` or match `vX.Y.Z` (example: v0.1.0).")

    print("✅ PR validation passed.")

if __name__ == "__main__":
    main()
