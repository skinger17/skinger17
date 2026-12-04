"""Write Headroom's latest release line into README.md (between the RELEASE markers).

Standard library only. Uses the public GitHub API; the workflow's token is sent
if present, which only raises the rate limit. Leaves README.md as is on any error.
"""
import datetime as dt
import json
import os
import re
import sys
import urllib.request

API = "https://api.github.com/repos/skinger17/headroom/releases/latest"
START, END = "<!-- RELEASE:START -->", "<!-- RELEASE:END -->"


def latest():
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "skinger17-profile-readme"}
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    with urllib.request.urlopen(urllib.request.Request(API, headers=headers), timeout=20) as resp:
        return json.load(resp)


def line(rel):
    tag = re.sub(r"[^\w.\-]", "", rel.get("tag_name", ""))
    url = rel.get("html_url", "")
    if not tag or not url.startswith("https://github.com/skinger17/headroom/releases/"):
        return None
    when = dt.datetime.fromisoformat(rel["published_at"].replace("Z", "+00:00"))
    return f"Latest Headroom release: [{tag}]({url}), {when.day} {when:%b %Y}."


def main():
    try:
        text = line(latest())
    except Exception as exc:
        print(f"Release not read, README left as is: {exc}")
        return 0
    if not text:
        print("Unexpected release data, README left as is.")
        return 0
    tag = re.search(r"\[(v[\w.\-]+)\]", text)
    if tag:  # the Headroom workbench card shows the version too
        with open("assets/release.txt", "w", encoding="utf-8") as f:
            f.write(tag.group(1) + "\n")
    with open("README.md", encoding="utf-8") as f:
        readme = f.read()
    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
    if not pattern.search(readme):
        print("Markers missing in README.md")
        return 1
    updated = pattern.sub(lambda _: f"{START}\n{text}\n{END}", readme)
    if updated != readme:
        with open("README.md", "w", encoding="utf-8") as f:
            f.write(updated)
        print("README updated:", text)
    else:
        print("Release unchanged.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
