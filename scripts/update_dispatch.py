#!/usr/bin/env python3
"""
Refresh the FIELD DISPATCH block in README.md with the latest public repositories
for zhehao668-cpu using only the Python standard library (zero pip dependencies).
"""

import json
import os
import re
import urllib.request
from datetime import datetime, timezone

USERNAME = os.environ.get("GITHUB_USERNAME", "zhehao668-cpu")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
README_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "README.md")

FALLBACK_NOTES = {
    "mini-games": "Afterlight (v4.1 PWA) & Echo in the Dark",
    "DSC5003-campus-lost-found": "Campus Lost & Found full-stack + SQLite eval",
    "family-travel-album": "Interactive map album + Worker cloud sync",
}


def fetch_repos(username: str, limit: int = 4) -> list[dict]:
    url = f"https://api.github.com/users/{username}/repos?sort=pushed&direction=desc&per_page=10"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": f"{username}-profile-dispatch",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    repos = [r for r in data if not r.get("fork") and r.get("name") != username]
    return repos[:limit]


def format_block(repos: list[dict]) -> str:
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    lines = [
        "```text",
        f"SYNCED  //  {today} · AUTO-UPDATED VIA GITHUB ACTIONS",
        "",
    ]
    for idx, repo in enumerate(repos, start=1):
        name = repo["name"]
        full_name = repo["full_name"]
        lang = (repo.get("language") or "Markdown").ljust(12)
        desc = (repo.get("description") or FALLBACK_NOTES.get(name, "Public repository")).strip()
        if len(desc) > 52:
            desc = desc[:49] + "..."
        lines.append(f"  [{idx:02d}]  {full_name:<40}  {lang} {desc}")
    lines.append("```")
    return "\n".join(lines)


def update_readme(block: str) -> bool:
    with open(README_PATH, "r", encoding="utf-8") as f:
        content = f.read()

    pattern = re.compile(r"(<!-- DISPATCH:START -->\n)(.*?)(\n<!-- DISPATCH:END -->)", re.DOTALL)
    new_content, count = pattern.subn(rf"\g<1>{block}\g<3>", content, count=1)
    if count == 0:
        raise RuntimeError("Could not find DISPATCH markers in README.md")

    if new_content != content:
        with open(README_PATH, "w", encoding="utf-8") as f:
            f.write(new_content)
        return True
    return False


def main() -> None:
    repos = fetch_repos(USERNAME, limit=4)
    if not repos:
        print("No public repositories found; keeping existing dispatch block.")
        return
    block = format_block(repos)
    changed = update_readme(block)
    print("README updated." if changed else "README already up to date.")


if __name__ == "__main__":
    main()
