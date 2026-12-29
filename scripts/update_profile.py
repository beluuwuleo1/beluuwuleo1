import datetime as dt, json, os, re, sys, urllib.error, urllib.parse, urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo

OWNER = "beluuwuleo1"
PROFILE = OWNER + "/" + OWNER
START = "<!-- AUTO-PROJECT-START -->"
END = "<!-- AUTO-PROJECT-END -->"
API = "https://api.github.com"
LOCAL_TZ = ZoneInfo("Asia/Bangkok")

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

def fetch_repositories():
    repos, page = [], 1
    while True:
        batch = get(API + "/users/" + OWNER + "/repos?type=owner&sort=pushed&direction=desc&per_page=100&page=" + str(page))
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1
    return repos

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

def activity_groups(repos, now):
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    yesterday_start = today_start - dt.timedelta(days=1)
    month_start = today_start.replace(day=1)
    one_hour_ago = now - dt.timedelta(hours=1)
    two_hours_ago = now - dt.timedelta(hours=2)
    groups = [
        ("🕐 Last hour", []),
        ("🕑 1–2 hours ago", []),
        ("📅 Earlier today", []),
        ("🌙 Yesterday", []),
        ("🗓️ Earlier this month", []),
    ]
    for repo in repos:
        if repo.get("full_name", "").lower() == PROFILE.lower() or repo.get("archived") or repo.get("fork"):
            continue
        pushed = repo.get("pushed_at")
        if not pushed:
            continue
        try:
            timestamp = dt.datetime.fromisoformat(pushed.replace("Z", "+00:00")).astimezone(LOCAL_TZ)
        except ValueError:
            continue
        if timestamp > now or timestamp < month_start:
            continue
        if one_hour_ago <= timestamp <= now:
            groups[0][1].append((repo, timestamp))
        elif two_hours_ago <= timestamp < one_hour_ago:
            groups[1][1].append((repo, timestamp))
        elif today_start <= timestamp < two_hours_ago:
            groups[2][1].append((repo, timestamp))
        elif yesterday_start <= timestamp < today_start:
            groups[3][1].append((repo, timestamp))
        elif month_start <= timestamp < yesterday_start:
            groups[4][1].append((repo, timestamp))
    for _, items in groups:
        items.sort(key=lambda item: item[1], reverse=True)
    return groups

def render(groups, now):
    lines = [
        START,
        "---",
        "## 🚀 What I've Been Building",
        "",
        "<sub>Projects are grouped by their latest push. Refreshed automatically every hour (Thailand time).</sub>",
        "",
    ]
    for heading, items in groups:
        lines.extend(["### " + heading, ""])
        if not items:
            lines.extend(["<sub>No project updates in this period.</sub>", ""])
            continue
        for repo, timestamp in items:
            name = repo.get("name") or repo["full_name"].split("/", 1)[-1]
            url = repo.get("html_url") or "https://github.com/" + repo["full_name"]
            summary = intro(project_readme(repo), repo.get("description") or "")
            lines.extend(["**[" + name + "](" + url + ")**", "", summary])
            language = repo.get("language")
            if language:
                lines.extend(["", "`" + clean(language) + "`"])
            lines.extend(["", "<sub>Last push: " + timestamp.strftime("%d %b · %H:%M") + " (Thailand time)</sub>", ""])
    lines.extend(["<sub>Last refreshed: " + now.strftime("%d %b %Y · %H:%M") + " (Thailand time)</sub>", END])
    return "\n".join(lines)

def main():
    path = Path("README.md")
    if not path.exists():
        raise RuntimeError("README.md was not found.")
    original = path.read_text(encoding="utf-8")
    if (START in original) != (END in original):
        raise RuntimeError("Only one managed-section marker exists; refusing to edit.")
    now = dt.datetime.now(LOCAL_TZ)
    groups = activity_groups(fetch_repositories(), now)
    section = render(groups, now)
    if START in original:
        pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.DOTALL)
        updated, count = pattern.subn(lambda _: section, original, count=1)
        if count != 1:
            raise RuntimeError("Could not safely locate managed section.")
    else:
        updated = original.rstrip() + "\n\n" + section + "\n"
    if updated != original:
        path.write_text(updated, encoding="utf-8")
    print("Updated project activity groups: " + ", ".join(heading + "=" + str(len(items)) for heading, items in groups))

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print("Hourly profile update failed: " + str(exc), file=sys.stderr)
        raise
