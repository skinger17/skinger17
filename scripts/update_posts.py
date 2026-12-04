"""Refresh the "Latest writing" list in README.md from the site's RSS feed.

Standard library only. Writes the five newest posts between the POSTS markers,
with the profile link tags. Leaves README.md untouched if the feed fails.
"""
import email.utils
import html
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET

FEED = "https://sameerkinger.com/feed/"
TAGS = "utm_source=github&utm_medium=social&utm_campaign=profile"
COUNT = 5
START, END = "<!-- POSTS:START -->", "<!-- POSTS:END -->"


def fetch_items():
    req = urllib.request.Request(FEED, headers={"User-Agent": "skinger17-profile-readme"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        root = ET.fromstring(resp.read())
    for item in root.iter("item"):
        title = html.unescape(item.findtext("title", "")).strip()
        link = item.findtext("link", "").strip()
        date = email.utils.parsedate_to_datetime(item.findtext("pubDate", ""))
        # Only posts on the site itself, never a link the feed points elsewhere.
        if title and link.startswith("https://sameerkinger.com/"):
            yield title, link, date


def line(title, link, date):
    title = title.replace("[", "(").replace("]", ")")
    sep = "&" if "?" in link else "?"
    day = f"{date.day} {date:%b %Y}"
    return f"- [{title}]({link}{sep}{TAGS}) · {day}"


def main():
    try:
        items = sorted(fetch_items(), key=lambda i: i[2], reverse=True)[:COUNT]
    except Exception as exc:  # keep the old list if the site is down
        print(f"Feed not read, README left as is: {exc}")
        return 0
    if not items:
        print("Feed had no posts, README left as is.")
        return 0
    block = "\n".join(line(*i) for i in items)
    with open("README.md", encoding="utf-8") as f:
        readme = f.read()
    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
    if not pattern.search(readme):
        print("Markers missing in README.md")
        return 1
    updated = pattern.sub(lambda _: f"{START}\n{block}\n{END}", readme)
    if updated != readme:
        with open("README.md", "w", encoding="utf-8") as f:
            f.write(updated)
        print("README updated.")
    else:
        print("No new posts.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
