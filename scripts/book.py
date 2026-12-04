"""Redraw the "Currently reading" block.

When you start a new book, change these three lines, then run:  python3 scripts/book.py
(The ISBN is on the back of the book, or on its Open Library page.)
"""
BOOK = {
    "isbn": "9781492180746",
    "title": "The Mom Test",
    "author": "Rob Fitzpatrick",
}

import base64, html, os, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SANS = "-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif"
THEMES = {"light": ("#121212", "#212122"), "dark": ("#f4f4f4", "#dbdbdc")}  # same as the Spotify card: 10px padding, 10px gap after the cover

req = urllib.request.Request(f"https://covers.openlibrary.org/b/isbn/{BOOK['isbn']}-M.jpg?default=false", headers={"User-Agent": "profile-readme"})
cover = base64.b64encode(urllib.request.urlopen(req, timeout=60).read()).decode()
title, author = html.escape(BOOK["title"]), html.escape(BOOK["author"])

# Optical centring: measure the text (Helvetica-style widths, which the system font is close to),
# then centre cover + text as one group in the column. A long title fills the column and starts
# at the normal left edge; a short one moves in so the block doesn't look left-heavy.
W = dict(zip("abcdefghijklmnopqrstuvwxyz", [556,556,500,556,556,278,556,556,222,222,500,222,833,556,556,556,556,333,500,278,556,500,722,500,500,500]))
W.update(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", [667,667,722,722,667,611,778,722,278,500,667,556,833,722,778,667,778,722,667,611,722,667,944,667,667,611]))
W.update({" ": 278, "'": 191, "’": 222, ":": 278, ",": 278, ".": 278, "-": 333, "&": 667, "!": 278, "?": 556})
def width(text, size, bold=False):
    return sum(W.get(ch, 556) for ch in text) / 1000 * size * (1.08 if bold else 1.05)

text_w = max(width(BOOK["title"], 14, True), width(BOOK["author"], 14))
group = 43 + 10 + text_w
x = max(10, (320 - group) / 2)  # never left of the normal 10px edge
SCALE = 270 / 320  # the label image is drawn at 270 units, the book at 320, both shown at the same width
LABEL = {"light": "#6B6B6B", "dark": "#8C8C8C"}

for mode, (one, two) in THEMES.items():
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 84" width="320" height="84" role="img" aria-label="{title} by {author}">
<clipPath id="r"><rect x="{x:.1f}" y="10" width="43" height="64" rx="1"/></clipPath>
<image href="data:image/jpeg;base64,{cover}" x="{x:.1f}" y="10" width="43" height="64" preserveAspectRatio="xMidYMid slice" clip-path="url(#r)"/>
<text x="{x + 53:.1f}" y="30" style="font-family:{SANS};font-weight:500;font-size:14px;fill:{one}">{title}</text>
<text x="{x + 53:.1f}" y="50" style="font-family:{SANS};font-size:14px;fill:{two}">{author}</text>
</svg>'''
    open(os.path.join(ROOT, "assets", f"book-{mode}.svg"), "w").write(svg)
    # move the "Reading" label with the group so they stay left-aligned with each other
    label = open(os.path.join(ROOT, "assets", f"label-reading-{mode}.svg")).read()
    import re
    label = re.sub(r'<text x="[0-9.]+"', f'<text x="{x * SCALE:.1f}"', label, count=1)
    open(os.path.join(ROOT, "assets", f"label-reading-{mode}.svg"), "w").write(label)
print(f"Book updated: {BOOK['title']} (group starts at x={x:.0f} of 320)")
