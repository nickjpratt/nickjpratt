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

for mode, (one, two) in THEMES.items():
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 84" width="320" height="84" role="img" aria-label="{title} by {author}">
<clipPath id="r"><rect x="10" y="10" width="43" height="64" rx="1"/></clipPath>
<image href="data:image/jpeg;base64,{cover}" x="10" y="10" width="43" height="64" preserveAspectRatio="xMidYMid slice" clip-path="url(#r)"/>
<text x="63" y="30" style="font-family:{SANS};font-weight:500;font-size:14px;fill:{one}">{title}</text>
<text x="63" y="50" style="font-family:{SANS};font-size:14px;fill:{two}">{author}</text>
</svg>'''
    open(os.path.join(ROOT, "assets", f"book-{mode}.svg"), "w").write(svg)
print("Book updated:", BOOK["title"])
