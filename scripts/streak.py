"""Redraw the shipping-streak block from live data.

Pulls the numbers from streak-stats (which counts private contributions when they're
turned on in the profile) and draws them at the Spotify and book blocks' size: 320 x 84.

Run:  python3 scripts/streak.py   (a GitHub Action also runs it every day)
      python3 scripts/streak.py --all DIR   writes every style into DIR, to compare
"""
import json, os, sys, urllib.request

STYLE = "classic"  # classic | numbers | ring
USER = "nickjpratt"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SANS = "-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif"
THEMES = {
    "light": {"one": "#121212", "two": "#212122", "quiet": "#6B6B6B", "ring": "#5F8F6B", "track": "#E4E4E4", "rule": "#E4E4E4"},
    "dark": {"one": "#f4f4f4", "two": "#dbdbdc", "quiet": "#8C8C8C", "ring": "#7FC28E", "track": "#262626", "rule": "#262626"},
}

req = urllib.request.Request(f"https://streak-stats.demolab.com/?user={USER}&type=json", headers={"User-Agent": "profile-readme"})
data = json.load(urllib.request.urlopen(req, timeout=60))
current, longest, total = data["currentStreak"]["length"], data["longestStreak"]["length"], data["totalContributions"]


def t(x, y, text, size, color, weight=400, anchor="start"):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" style="font-family:{SANS};font-weight:{weight};'
            f'font-size:{size}px;fill:{color}">{text}</text>')


def ring(cx, cy, r, c, width=3):
    frac = min(current, longest) / max(longest, 1)
    circ = 2 * 3.14159 * r
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{c["track"]}" stroke-width="{width}"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{c["ring"]}" stroke-width="{width}" stroke-linecap="round" '
            f'stroke-dasharray="{circ * frac:.1f} {circ:.1f}" transform="rotate(-90 {cx} {cy})"/>')


def classic(c):
    # the original card's three columns, shrunk to this size: total | ring with current | longest
    cols = [57, 160, 263]  # first column starts at x=10, like the other blocks
    rules = "".join(f'<line x1="{x}" y1="16" x2="{x}" y2="68" stroke="{c["rule"]}"/>' for x in (106, 214))
    return (rules
            + t(cols[0], 40, f"{total:,}", 16, c["one"], 600, "middle") + t(cols[0], 58, "Total contributions", 10, c["quiet"], 400, "middle")
            + ring(cols[1], 32, 17, c) + t(cols[1], 38, current, 15, c["one"], 600, "middle")
            + t(cols[1], 68, "Current streak", 10, c["one"], 600, "middle")
            + t(cols[2], 40, longest, 16, c["one"], 600, "middle") + t(cols[2], 58, "Longest streak", 10, c["quiet"], 400, "middle"))


def numbers(c):
    # three plain stats, left-aligned like the other blocks' text
    out = ""
    for x, big, small in [(10, current, "day streak"), (110, longest, "longest"), (210, f"{total:,}", "contributions")]:
        out += t(x, 40, big, 22, c["one"], 500) + t(x, 58, small, 13, c["quiet"])
    return out


def ring_style(c):
    one = f"{current}-day streak" if current != 1 else "1-day streak"
    return (ring(42, 42, 27, c) + t(42, 48, current, 18, c["one"], 600, "middle")
            + t(84, 30, one, 14, c["one"], 500) + t(84, 50, f"Longest {longest} days · {total:,} total", 14, c["two"]))


STYLES = {"classic": classic, "numbers": numbers, "ring": ring_style}


def write(folder, style):
    for mode, c in THEMES.items():
        body = STYLES[style](c)
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 84" width="320" height="84" role="img" '
               f'aria-label="Shipping streak: {current} days now, longest {longest}, {total:,} contributions">{body}</svg>')
        name = f"streak-{mode}.svg" if folder.endswith("assets") else f"streak-{style}-{mode}.svg"
        open(os.path.join(folder, name), "w").write(svg)


if len(sys.argv) == 3 and sys.argv[1] == "--all":
    os.makedirs(sys.argv[2], exist_ok=True)
    for style in STYLES:
        write(sys.argv[2], style)
else:
    write(os.path.join(ROOT, "assets"), STYLE)
print(f"streak {current}, longest {longest}, total {total:,}")
