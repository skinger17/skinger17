"""Write the book on Sameer's desk (from The Shelf) into README.md, between the DESK markers.

Standard library only. Leaves README.md as is if the page can't be read.
"""
import html
import re
import sys
import urllib.request

PAGE = "https://sameerkinger.com/the-shelf/"
LINK = PAGE + "?utm_source=github&utm_medium=social&utm_campaign=profile"
START, END = "<!-- DESK:START -->", "<!-- DESK:END -->"


def clean(s):
    s = html.unescape(re.sub(r"<[^>]+>", "", s))
    return re.sub(r"\s+", " ", s).strip().replace("[", "(").replace("]", ")")


def desk():
    req = urllib.request.Request(PAGE, headers={"User-Agent": "skinger17-profile-readme"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        page = resp.read().decode("utf-8", "replace")
    t = re.search(r'class="lsh-desktitle">(.*?)</span>', page, re.S)
    a = re.search(r'class="lsh-deskby">(.*?)</span>', page, re.S)
    if not t:
        return None
    title, by = clean(t.group(1)), clean(a.group(1)) if a else ""
    if not (1 <= len(title) <= 120) or len(by) > 80:
        return None
    return f"Reading now: *{title}*{' by ' + by if by else ''}, from [The Shelf]({LINK})."


def main():
    try:
        text = desk()
    except Exception as exc:
        print(f"Shelf not read, README left as is: {exc}")
        return 0
    if not text:
        print("No book found, README left as is.")
        return 0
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
        print("Desk unchanged.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
