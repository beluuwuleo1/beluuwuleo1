#!/usr/bin/env python3
"""Update only the marked automated project section in README.md."""
import datetime as dt
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

OWNER = "beluuwuleo1"
PROFILE_REPO = OWNER + "/" + OWNER
START = "<!-- AUTO-PROJECT-START -->"
END = "<!-- AUTO-PROJECT-END -->"
API = "https://api.github.com"

def request(url, raw=False):
    headers = {"User-Agent": "profile-readme-updater", "Accept": "application/vnd.github.raw+json" if raw else "application/vnd.github+json"}
    token = os.getenv("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = "Bearer " + token
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as response:
        data = response.read()
    return data.decode("utf-8", errors="replace") if raw else json.loads(data.decode("utf-8"))

def clean_markdown(value):
    value = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", value)
    value = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1", value)
    value = value.replace(chr(96), "")
    value = re.sub(r"<[^>]+>", "", value)
    return re.sub(r"\s+", " ", value).strip()

def readme_intro(readme, fallback):
    for line in readme.splitlines():
        line = line.strip()
        if not line or line.startswith(("#", ">", "![", "[![", "<!--", "---", "|")):
            continue
        text = clean_markdown(line.lstrip("-* "))
        if len(text) >= 35:
            return text[:280].rstrip()
    return fallback or "An active open-source project by beluuwuleo1."

def feature_bullets(readme):
    found = []
    active = False
    for line in readme.splitlines():
        stripped = line.strip()
        if re.match(r"^#{1,4}\s+.*feature", stripped, re.IGNORECASE):
            active = True
            continue
        if active and stripped.startswith("#"):
            break
        if active and re.match(r"^[-*+]\s+", stripped):
            item = clean_markdown(re.sub(r"^[-*+]\s+", "", stripped))
            if len(item) >= 12:
                found.append(item[:150])
            if len(found) == 3:
                break
    return found

def latest_project():
    repos = request(API + "/users/" + OWNER + "/repos?type=owner&sort=pushed&direction=desc&per_page=100")
    candidates = [r for r in repos if r.get("full_name", "").lower() != PROFILE_REPO.lower() and not r.get("archived") and not r.get("fork") and r.get("pushed_at")]
    if not candidates:
        raise RuntimeError("No recently pushed public project repositories were found.")
    candidates.sort(key=lambda r: r.get("pushed_at") or "", reverse=True)
    for repo in candidates:
        branch = urllib.parse.quote(repo.get("default_branch") or "main", safe="/")
        for filename in ("README.md", "readme.md", "Readme.md"):
            url = "https://raw.githubusercontent.com/" + repo["full_name"] + "/" + branch + "/" + filename
            try:
                readme = request(url, raw=True)
                if readme.strip():
                    return repo, readme
            except (urllib.error.HTTPError, urllib.error.URLError):
                continue
    return candidates[0], ""

def render_section(repo, readme):
    full_name = repo["full_name"]
    title = repo.get("name") or full_name.split("/", 1)[-1]
    url = repo.get("html_url") or "https://github.com/" + full_name
    summary = readme_intro(readme, repo.get("description") or "")
    bullets = feature_bullets(readme)
    lines = [START, "---", "## 🚧 Currently Building", "", "**[" + title + "](" + url + ")**", "", summary]
    if bullets:
        lines.extend(["", "**Highlights**", ""])
        lines.extend("- " + item for item in bullets)
    pushed = repo.get("pushed_at")
    if pushed:
        try:
            date = dt.datetime.fromisoformat(pushed.replace("Z", "+00:00")).strftime("%Y-%m-%d")
            lines.extend(["", "<sub>Last project activity: " + date + " · Automatically refreshed daily</sub>"])
        except ValueError:
            pass
    lines.append(END)
    return "\n".join(lines)

def main():
    path = Path("README.md")
    if not path.exists():
        raise RuntimeError("README.md was not found.")
    original = path.read_text(encoding="utf-8")
    if (START in original) != (END in original):
        raise RuntimeError("Only one managed-section marker exists; refusing to edit.")
    repo, readme = latest_project()
    section = render_section(repo, readme)
    if START in original:
        pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.DOTALL)
        updated, count = pattern.subn(lambda _: section, original, count=1)
        if count != 1:
            raise RuntimeError("Could not safely locate the managed section.")
    else:
        updated = original.rstrip() + "\n\n" + section + "\n"
    if updated != original:
        path.write_text(updated, encoding="utf-8")
        print("Updated managed section with " + repo["full_name"])
    else:
        print("No changes needed; " + repo["full_name"] + " is already featured.")

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print("Profile README update failed: " + str(exc), file=sys.stderr)
        raise
