"""Build assets/hero.svg and assets/hero-phone.svg: the profile header with this week's Loud Letter question.

Standard library only. The question comes from the homepage's question sticker
(the same text the site shows after each Sunday send). If the site can't be read
or the text looks wrong, the last question in assets/question.txt is kept.

Fonts: Bricolage Grotesque and Source Serif 4 (SIL Open Font License), subset to
Basic Latin and embedded in the SVG, because GitHub's image proxy loads nothing
from outside the file.
"""
import html
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FONTS = json.loads((ROOT / "assets" / "fonts.json").read_text(encoding="utf-8"))
QFILE = ROOT / "assets" / "question.txt"
OUTS = {"wide": ROOT / "assets" / "hero.svg", "tall": ROOT / "assets" / "hero-phone.svg"}
SITE = "https://sameerkinger.com/"

BLUE, INK, LIME, WHITE = "#2f5bff", "#111111", "#c6f432", "#ffffff"
# Two layouts: wide for desktop, tall for phones (the README picks one by screen width).
LAYOUTS = {
    "wide": dict(W=1200, H=440, qm=(520, 430), sub_y=378, card=(730, 96), card_wh=(410, 250), sizes=(30, 28, 26, 24, 22, 20)),
    "tall": dict(W=720, H=800, qm=(430, 560), sub_y=372, card=(56, 432), card_wh=(600, 300), sizes=(40, 36, 32, 30, 28, 26)),
}


def fetch_question():
    req = urllib.request.Request(SITE, headers={"User-Agent": "skinger17-profile-readme"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        page = resp.read().decode("utf-8", "replace")
    m = re.search(r'class="lp-sticker"[^>]*>.{0,400}?<em>(.*?)</em>', page, re.S)
    if not m:
        return None
    text = html.unescape(re.sub(r"<[^>]+>", "", m.group(1))).strip()
    text = re.sub(r"\s+", " ", text)
    # A question, of a sane length, in characters the embedded font has.
    if not (12 <= len(text) <= 140 and text.endswith("?")):
        return None
    if any(ch not in FONTS["serifit"]["widths"] for ch in text):
        return None
    return text


# The moving headline: typed one line at a time, in a loop (his ask, 4 Dec).
TYPED = [
    "I've led teams for 13+ years.",
    "I write about leadership.",
    "I ask better questions.",
    "I build small tools on Sundays.",
]
SLOT = 4.0  # seconds per line
MONO = "ui-monospace,'SF Mono',Menlo,Consolas,'DejaVu Sans Mono',monospace"
MONO_EM = 0.6  # advance of one monospace character, in em


def typing(x, y, size, color, mono=False):
    """SVG and CSS for the typed line.

    SMIL, not CSS: Safari won't animate a clip-path's rect with CSS, so every line
    showed at once there. Each line's clip width steps one character at a time
    (calcMode discrete), works in Chrome, Safari and Firefox inside GitHub's <img>.
    SMIL ignores reduced-motion, so CSS swaps the animated group for a still line.
    """
    n = len(TYPED)
    cycle = SLOT * n
    def tl(line):  # mono: pin the width so the caret lands right in any monospace font
        return f' textLength="{MONO_EM * size * len(line):.1f}" lengthAdjust="spacingAndGlyphs"' if mono else ""

    svg = ['<g class="anim">']
    for i, line in enumerate(TYPED):
        start = i * SLOT
        step = SLOT * 0.45 / len(line)
        times, widths, carets = [0.0], [0.0], [x]
        for k in range(1, len(line) + 1):
            t = start + k * step
            w = (MONO_EM * size * k if mono else width(line[:k], "brico700", size)) + 2
            times.append(t / cycle)
            widths.append(w)
            carets.append(x + w)
        times.append((start + SLOT * 0.92) / cycle)
        widths.append(0.0)
        carets.append(x)
        if times[1] <= 0:  # keyTimes must rise
            times[1] = 0.0001
        kt = ";".join(f"{t:.5f}" for t in times)
        wv = ";".join(f"{w:.1f}" for w in widths)
        cv = ";".join(f"{c:.1f}" for c in carets)
        on = ";".join(["0"] + ["1"] * len(line) + ["0"])
        svg.append(
            f'<clipPath id="c{i}"><rect x="{x}" y="{y - size}" width="0" height="{size * 1.4:.0f}">'
            f'<animate attributeName="width" dur="{cycle:.0f}s" repeatCount="indefinite" calcMode="discrete" keyTimes="{kt}" values="{wv}"/>'
            f"</rect></clipPath>"
            f'<text class="ty" x="{x}" y="{y}" clip-path="url(#c{i})"{tl(line)}>{esc(line)}</text>'
            f'<rect x="{x}" y="{y - size * 0.82:.1f}" width="{MONO_EM * size if mono else 3:.1f}" height="{size * 0.98:.1f}" fill="{color}" opacity="0">'
            f'<animate attributeName="x" dur="{cycle:.0f}s" repeatCount="indefinite" calcMode="discrete" keyTimes="{kt}" values="{cv}"/>'
            f'<animate attributeName="opacity" dur="{cycle:.0f}s" repeatCount="indefinite" calcMode="discrete" keyTimes="{kt}" values="{on}"/>'
            f"</rect>"
        )
    svg.append("</g>")
    svg.append(f'<text class="ty still" x="{x}" y="{y}"{tl(TYPED[0])}>{esc(TYPED[0])}</text>')
    family = MONO if mono else "brico700"
    css = (
        f".ty{{font:{'600 ' if mono else ''}{size}px {family};fill:{color}}}.still{{display:none}}"
        "@media (prefers-reduced-motion:reduce){.anim{display:none}.still{display:inline}}"
    )
    return css, "".join(svg)


def width(text, font, size, spacing=0.0):
    w = FONTS[font]["widths"]
    return sum(w.get(ch, 0.55) for ch in text) * size + spacing * max(len(text) - 1, 0)


def wrap(text, font, size, max_w):
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if cur and width(trial, font, size) > max_w:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return lines


def esc(s):
    return html.escape(s, quote=True)


def build(question, layout="wide"):
    L = LAYOUTS[layout]
    W, H = L["W"], L["H"]
    # Card text: shrink until it fits in four lines.
    card_w, card_h = L["card_wh"]
    for size in L["sizes"]:
        lines = wrap(question, "serifit", size, card_w - 56)
        if len(lines) <= 4:
            break
    lead = size * 1.2
    q_top = 52 + size * 1.5 if len(lines) <= 3 else 50 + size * 1.25
    q_text = "".join(
        f'<tspan x="28" y="{q_top + i * lead:.1f}">{esc(l)}</tspan>' for i, l in enumerate(lines)
    )

    head_size = 96
    pill_w = width("curiosity.", "brico800", head_size, spacing=-3) + 44

    faces = "".join(
        f"@font-face{{font-family:{name};src:url(data:font/woff;base64,{FONTS[name]['woff']}) format('woff');}}"
        for name in ("brico800", "brico700", "serifit")
    )
    style = f"""{faces}
.k{{font:700 19px {MONO};fill:{LIME}}}
.lbl{{font:500 14px {MONO};fill:{WHITE}}}
.h{{font:{head_size}px brico800;letter-spacing:-3px;fill:{WHITE}}}
.s{{font:21px brico700;fill:{WHITE};opacity:.92}}
.ck{{font:{13 if layout == "wide" else 16}px brico700;letter-spacing:1.4px;fill:{INK}}}
.q{{font:{size}px serifit;fill:{INK}}}
.cta{{font:{15 if layout == "wide" else 19}px brico700;fill:{INK}}}
.qm{{font:520px serifit;fill:{WHITE};opacity:.13}}
.pill{{transform-box:fill-box;transform-origin:left center;animation:grow .7s cubic-bezier(.2,.8,.2,1) .2s both}}
.card{{animation:drop .8s cubic-bezier(.2,.9,.25,1.15) .5s both}}
@keyframes grow{{from{{transform:scaleX(.2);opacity:0}}to{{transform:none;opacity:1}}}}
@keyframes drop{{from{{transform:translateY(-26px);opacity:0}}to{{transform:none;opacity:1}}}}
@media (prefers-reduced-motion:reduce){{.pill,.card{{animation:none}}}}"""

    title = f"Sameer Kinger. Lead with curiosity. This week's Loud Letter question: {question}"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t">
<title id="t">{esc(title)}</title>
<style>{style}</style>
<defs><pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="{WHITE}" stroke-opacity=".09" stroke-width="1.5"/></pattern>
<clipPath id="panel"><rect x="3" y="3" width="{W - 6}" height="{H - 6}" rx="40"/></clipPath></defs>
<rect x="3" y="3" width="{W - 6}" height="{H - 6}" rx="40" fill="{BLUE}"/>
<rect x="3" y="3" width="{W - 6}" height="{H - 6}" fill="url(#grid)" clip-path="url(#panel)"/>
<rect x="3" y="3" width="{W - 6}" height="{H - 6}" rx="40" fill="none" stroke="{INK}" stroke-width="4"/>
<text class="qm" x="{L['qm'][0]}" y="{L['qm'][1]}" aria-hidden="true">?</text>
<text class="k" x="64" y="86">// sameer kinger · leadership, unfiltered</text>
<text class="h" x="60" y="196">Lead with</text>
<g class="pill"><rect x="56" y="222" width="{pill_w:.0f}" height="104" rx="22" fill="{INK}"/></g>
<text class="h" x="78" y="301">curiosity.</text>
<text class="s" x="64" y="{L['sub_y']}">I write about leadership, goals and asking better questions.</text>
<g class="card"><g transform="translate({L['card'][0]} {L['card'][1]}) rotate(-3)">
<rect x="9" y="9" width="{card_w}" height="{card_h}" rx="22" fill="{INK}"/>
<rect width="{card_w}" height="{card_h}" rx="22" fill="{LIME}" stroke="{INK}" stroke-width="3.5"/>
<text class="ck" x="28" y="{46 if layout == "wide" else 52}">THIS WEEK'S QUESTION</text>
<text class="q">{q_text}</text>
<text class="cta" x="28" y="{card_h - 28}">Sit with it in the Loud Letter →</text>
</g></g>
<text class="lbl" x="{W - 44}" y="{H - 30}" text-anchor="end">question.txt · refreshed every Sunday</text>
</svg>
"""


# The typing line above the header: a terminal prompt, one version per GitHub theme.
TYPING_OUTS = {
    "dark": (ROOT / "assets" / "typing-dark.svg", LIME, "#8b949e"),   # lime on GitHub dark: 15:1; prompt 6.2:1
    "light": (ROOT / "assets" / "typing-light.svg", BLUE, "#57606a"), # blue on white: 5.2:1; prompt 6.4:1
}
PROMPT = "sameer@sunday:~$"


def build_typing(color, muted):
    size = 26
    w, h = 820, 48
    px = 4 + MONO_EM * size * (len(PROMPT) + 1)
    ty_css, ty_svg = typing(px, 33, size, color, mono=True)
    plen = MONO_EM * size * len(PROMPT)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-labelledby="t">
<title id="t">{esc(" ".join(TYPED))}</title>
<style>{ty_css}.p{{font:600 {size}px {MONO};fill:{muted}}}</style>
<text class="p" x="4" y="33" textLength="{plen:.1f}" lengthAdjust="spacingAndGlyphs">{esc(PROMPT)}</text>
{ty_svg}
</svg>
"""


# The workbench: one card per build, each its own image so each can link somewhere.
PAPER, RED = "#f6f1e7", "#d9301a"
RELEASE = ROOT / "assets" / "release.txt"
CARDS = [
    # file, path label, title, chip, band colour, band text colour, tilt, lines (his words where he has them)
    ("card-headroom", "~/headroom", "Headroom", "OPEN SOURCE", BLUE, WHITE, -1.5,
     ["Sprint capacity and stand-ups for", "Scrum teams, in one offline HTML file."]),
    ("card-site", "~/sameerkinger.com", "sameerkinger.com", "LIVE", LIME, INK, 1.2,
     ["Where I write about leading people.", "Runs on Loud Paper, my own theme."]),
    ("card-cafe", "~/the-daily-brew-cafe", "The Daily Brew Cafe", "UP & RUNNING", RED, WHITE, 1.0,
     ["A coffee blog today,", "a little café tomorrow."]),
    ("card-canvas", "~/wanderer-canvas", "Wanderer Canvas", "FRESH OUT", INK, WHITE, -1.2,
     ["A slow-travel journal: long stories,", "practical guides, small moments."]),
]


def build_card(file, path, title, chip, band, band_ink, tilt, lines, version=None):
    W, H = 600, 300
    cw, ch = 560, 250  # card inside the canvas, room for tilt and shadow
    faces = "".join(
        f"@font-face{{font-family:{n};src:url(data:font/woff;base64,{FONTS[n]['woff']}) format('woff');}}"
        for n in ("brico800", "serifit")
    )
    chip_text = f"{chip} · {version}" if version else chip
    chip_w = MONO_EM * 15 * len(chip_text) + 26
    body = "".join(f'<text class="d" x="28" y="{168 + i * 30}">{esc(l)}</text>' for i, l in enumerate(lines))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t">
<title id="t">{esc(title)}: {esc(" ".join(lines))}</title>
<style>{faces}
.p{{font:600 17px {MONO};fill:{band_ink}}}
.t{{font:40px brico800;letter-spacing:-1px;fill:{INK}}}
.d{{font:22px serifit;fill:{INK}}}
.c{{font:700 15px {MONO};fill:{INK}}}
.cd{{animation:in .6s cubic-bezier(.2,.9,.25,1.15) .3s both}}
@keyframes in{{from{{transform:translateY(14px);opacity:0}}to{{transform:none;opacity:1}}}}
@media (prefers-reduced-motion:reduce){{.cd{{animation:none}}}}</style>
<g class="cd"><g transform="translate(20 22) rotate({tilt} {cw / 2} {ch / 2})">
<rect x="8" y="8" width="{cw}" height="{ch}" rx="20" fill="{INK}"/>
<rect width="{cw}" height="{ch}" rx="20" fill="{PAPER}" stroke="{INK}" stroke-width="3.5"/>
<path d="M1.75 21.75a20 20 0 0 1 20-20h{cw - 43.5}a20 20 0 0 1 20 20v28.25h-{cw - 3.5}z" fill="{band}"/>
<line x1="1.75" y1="50" x2="{cw - 1.75}" y2="50" stroke="{INK}" stroke-width="3.5"/>
<circle cx="{cw - 70}" cy="26" r="7" fill="{PAPER}" stroke="{INK}" stroke-width="2.5"/>
<circle cx="{cw - 48}" cy="26" r="7" fill="{PAPER}" stroke="{INK}" stroke-width="2.5"/>
<circle cx="{cw - 26}" cy="26" r="7" fill="{PAPER}" stroke="{INK}" stroke-width="2.5"/>
<text class="p" x="22" y="32">{esc(path)}</text>
<text class="t" x="26" y="112">{esc(title)}</text>
{body}
<rect x="{cw - chip_w - 22}" y="{ch - 50}" width="{chip_w:.0f}" height="30" rx="15" fill="{LIME if band != LIME else PAPER}" stroke="{INK}" stroke-width="2.5"/>
<text class="c" x="{cw - chip_w / 2 - 22:.1f}" y="{ch - 30}" text-anchor="middle">{esc(chip_text)}</text>
</g></g>
</svg>
"""


def main():
    for out, color, muted in TYPING_OUTS.values():
        svg = build_typing(color, muted)
        if not out.exists() or out.read_text(encoding="utf-8") != svg:
            out.write_text(svg, encoding="utf-8")
            print(f"{out.name} built.")
    version = RELEASE.read_text(encoding="utf-8").strip() if RELEASE.exists() else None
    for c in CARDS:
        out = ROOT / "assets" / f"{c[0]}.svg"
        svg = build_card(*c, version=version if c[0] == "card-headroom" else None)
        if not out.exists() or out.read_text(encoding="utf-8") != svg:
            out.write_text(svg, encoding="utf-8")
            print(f"{out.name} built.")
    old = QFILE.read_text(encoding="utf-8").strip() if QFILE.exists() else None
    try:
        q = fetch_question()
    except Exception as exc:  # site down: keep what we have
        print(f"Site not read: {exc}")
        q = None
    q = q or old
    if not q:
        print("No question available; hero left as is.")
        return 0
    QFILE.write_text(q + "\n", encoding="utf-8")
    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8")
    alt = re.sub(
        r'(alt="Sameer Kinger\. Lead with curiosity\. This week\'s Loud Letter question: )[^"]*(")',
        lambda m: m.group(1) + esc(q) + m.group(2), text)
    if alt != text:
        readme.write_text(alt, encoding="utf-8")
    for layout, out in OUTS.items():
        svg = build(q, layout)
        if not out.exists() or out.read_text(encoding="utf-8") != svg:
            out.write_text(svg, encoding="utf-8")
            print(f"{out.name} built: {q}")
        else:
            print(f"{out.name} unchanged.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
