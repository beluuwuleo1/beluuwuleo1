import datetime as dt, json, os, re, sys, urllib.error, urllib.parse, urllib.request
from pathlib import Path

OWNER = "beluuwuleo1"
PROFILE = OWNER + "/" + OWNER
START = "<!-- AUTO-PROJECT-START -->"
END = "<!-- AUTO-PROJECT-END -->"
API = "https://api.github.com"

def get(url, raw=False):
    headers = {"User-Agent": "profile-readme-hourly-updater", "Accept": "application/vnd.github.raw+json" if raw else "application/vnd.github+json"}
    token = os.getenv("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = "Bearer " + token
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as response:
        data = response.read()
    return data.decode("utf-8", errors="replace") if raw else json.loads(data.decode("utf-8"))

def clean(value):
    value = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", value)
    value = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", value)
    value = value.replace(chr(96), "")
    value = re.sub(r"<[^>]+>", "", value)
    return re.sub(r"\s+", " ", value).strip()

def intro(readme, fallback):
    for line in readme.splitlines():
        line = line.strip()
        if not line or line.startswith(("#", ">", "![", "[![", "<!--", "---", "|")):
            continue
        value = clean(line.lstrip("-* "))
        if len(value) >= 25:
            return value[:260]
    return fallback or "An open-source project by beluuwuleo1."

def updated_repositories():
    now = dt.datetime.now(dt.timezone.utc)
    cutoff = now - dt.timedelta(hours=1)
    repos, page = [], 1
    while True:
        batch = get(API + "/users/" + OWNER + "/repos?type=owner&sort=pushed&direction=desc&per_page=100&page=" + str(page))
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1
    matches = []
    for repo in repos:
        if repo.get("full_name", "").lower() == PROFILE.lower() or repo.get("archived") or repo.get("fork"):
            continue
        pushed = repo.get("pushed_at")
        if not pushed:
            continue
        try:
            timestamp = dt.datetime.fromisoformat(pushed.replace("Z", "+00:00"))
        except ValueError:
            continue
        if cutoff <= timestamp <= now:
            matches.append(repo)
    matches.sort(key=lambda r: r.get("pushed_at", ""), reverse=True)
    return matches, now

def project_readme(repo):
    branch = urllib.parse.quote(repo.get("default_branch") or "main", safe="/")
    for name in ("README.md", "readme.md", "Readme.md"):
        url = "https://raw.githubusercontent.com/" + repo["full_name"] + "/" + branch + "/" + name
        try:
            content = get(url, raw=True)
            if content.strip():
                return content
        except (urllib.error.HTTPError, urllib.error.URLError):
            pass
    return ""

def render(repos, now):
    lines = [START, "---", "## 🚀 Projects Updated This Hour", ""]
    if not repos:
        lines.extend(["No project repositories were pushed in the last 60 minutes.", ""])
    for repo in repos:
        name = repo.get("name") or repo["full_name"].split("/", 1)[-1]
        url = repo.get("html_url") or "https://github.com/" + repo["full_name"]
        readme = project_readme(repo)
        summary = intro(readme, repo.get("description") or "")
        lines.extend(["### 🛠️ [" + name + "](" + url + ")", "", summary])
        language = repo.get("language")
        if language:
            lines.extend(["", chr(96) + clean(language) + chr(96)])
        pushed = repo.get("pushed_at")
        if pushed:
            stamp = dt.datetime.fromisoformat(pushed.replace("Z", "+00:00")).strftime("%H:%M UTC")
            lines.extend(["", "<sub>Last push: " + stamp + "</sub>"])
        lines.append("")
    lines.extend(["<sub>Automatically refreshed hourly · Rolling 60-minute window · " + now.strftime("%Y-%m-%d %H:%M UTC") + "</sub>", END])
    return "\n".join(lines)

def main():
    path = Path("README.md")
    if not path.exists():
        raise RuntimeError("README.md was not found.")
    original = path.read_text(encoding="utf-8")
    if (START in original) != (END in original):
        raise RuntimeError("Only one managed-section marker exists; refusing to edit.")
    repos, now = updated_repositories()
    section = render(repos, now)
    if START in original:
        pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.DOTALL)
        updated, count = pattern.subn(lambda _: section, original, count=1)
        if count != 1:
            raise RuntimeError("Could not safely locate managed section.")
    else:
        updated = original.rstrip() + "\n\n" + section + "\n"
    if updated != original:
        path.write_text(updated, encoding="utf-8")
    print("Listed " + str(len(repos)) + " repository update(s) from the last 60 minutes.")

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print("Hourly profile update failed: " + str(exc), file=sys.stderr)
        raise
