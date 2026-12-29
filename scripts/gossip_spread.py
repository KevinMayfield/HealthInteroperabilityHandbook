"""Generate the handbook diagram images/gossip_spread.svg for chapter 1 (A new station, or a train that no longer stops: how a notice spreads)."""

INK, MUTED = "#1d2b36", "#55636e"
TEAL, BLUE = "#00a499", "#0072ce"
SEAL = "#a4161a"
PAPER, PAPER_LINE, PAPER_INK = "#f7f1e1", "#d8ccae", "#3b2f1e"
SERIF = "Georgia, 'Times New Roman', serif"

W, H = 960, 650
o = []
a = o.append
a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif">')
a('<title>How a notice spreads along the line: each hub asks only its neighbours and fetches only a notice with a higher number, so NE&amp;Y&apos;s notice reaches a hub whose line never meets NE&amp;Y&apos;s</title>')
a(f'<rect width="{W}" height="{H}" fill="#fff"/>')
a(f'<text x="{W/2}" y="36" text-anchor="middle" font-size="22" font-weight="bold" fill="{INK}">How a notice spreads along the line</text>')
a(f'<text x="{W/2}" y="60" text-anchor="middle" font-size="13" fill="{MUTED}">Each hub asks only its neighbours, and fetches only a notice with a higher number (illustrative)</text>')

# three hubs in a row; the other region's line meets the North West's, not NE&Y's
COLS = {"NEY": 330, "NW": 580, "OTHER": 830}
HUB_Y = 150


def signal_box(x, y, title):
    a(f'<rect x="{x-34}" y="{y-30}" width="68" height="52" rx="3" fill="#fff" stroke="{INK}" stroke-width="4"/>')
    a(f'<path d="M{x-42} {y-28} L{x} {y-58} L{x+42} {y-28} z" fill="{INK}"/>')
    for wx in (x-24, x-6, x+12):
        a(f'<rect x="{wx}" y="{y-20}" width="12" height="14" fill="#ffcc00" stroke="{INK}" stroke-width="1.5"/>')
    a(f'<text x="{x}" y="{y+12}" text-anchor="middle" font-size="10" font-weight="bold" fill="{INK}">HUB</text>')
    a(f'<text x="{x}" y="{y+44}" text-anchor="middle" font-size="13" font-weight="bold" fill="{INK}">{title}</text>')


a(f'<line x1="{COLS["NEY"]}" y1="{HUB_Y}" x2="{COLS["NW"]}" y2="{HUB_Y}" stroke="{BLUE}" stroke-width="10" stroke-linecap="round"/>')
a(f'<text x="{(COLS["NEY"]+COLS["NW"])/2}" y="{HUB_Y-12}" text-anchor="middle" font-size="11" font-weight="bold" fill="{BLUE}">the Transpennine link</text>')
a(f'<line x1="{COLS["NW"]}" y1="{HUB_Y}" x2="{COLS["OTHER"]}" y2="{HUB_Y}" stroke="{INK}" stroke-width="8" stroke-linecap="round"/>')
signal_box(COLS["NEY"], HUB_Y, "NE&amp;Y hub")
signal_box(COLS["NW"], HUB_Y, "North West hub")
signal_box(COLS["OTHER"], HUB_Y, "Another region&apos;s hub")
a(f'<text x="{COLS["OTHER"]}" y="{HUB_Y+60}" text-anchor="middle" font-size="11" fill="{MUTED}">no line to NE&amp;Y</text>')

# the exchanges, one row each
ROWS = [
    (290, "1", "NE&amp;Y&apos;s timetable changes", ["Hospital C now served,", "lab system no longer stops"], None),
    (410, "2", "The North West asks", ["its neighbour, every", "few minutes"], ("NW", "NEY")),
    (530, "3", "The other hub asks", ["the North West: it has", "never met NE&amp;Y&apos;s line"], ("OTHER", "NW")),
]
# what each hub holds after each exchange: (number, note, just arrived)
HOLDS = [
    {"NEY": (18, "printed and sealed", True), "NW": (17, "old copy", False), "OTHER": (17, "old copy", False)},
    {"NEY": (18, "", False), "NW": (18, "seal checked, No. 17 replaced", True), "OTHER": (17, "old copy", False)},
    {"NEY": (18, "", False), "NW": (18, "", False), "OTHER": (18, "seal checked, No. 17 replaced", True)},
]
CW, CH = 140, 54


def notice(x, y, number, note, new):
    """A sealed NE&Y notice centred on (x, y): bright if it just arrived, faded if it's an old copy."""
    opacity = "" if number == 18 else ' opacity="0.5"'
    border, bw = (TEAL, 3) if new else (PAPER_LINE, 2)
    a(f'<g transform="translate({x - CW/2},{y - CH/2})"{opacity}>')
    a(f'<rect x="0" y="0" width="{CW}" height="{CH}" rx="3" fill="{PAPER}" stroke="{border}" stroke-width="{bw}"/>')
    a(f'<text x="10" y="20" font-size="12" font-weight="bold" fill="{PAPER_INK}" font-family="{SERIF}">NE&amp;Y · No. {number}</text>')
    if note:
        words, lines = note.split(), [""]
        for w_ in words:
            if len(lines[-1]) + len(w_) > 15:
                lines.append("")
            lines[-1] = (lines[-1] + " " + w_).strip()
        for i, t in enumerate(lines[:2]):
            a(f'<text x="10" y="{35 + i*12}" font-size="9.5" fill="{PAPER_INK}">{t}</text>')
    a(f'<circle cx="{CW-18}" cy="{CH/2}" r="13" fill="{SEAL}"/>')
    a(f'<circle cx="{CW-18}" cy="{CH/2}" r="9" fill="none" stroke="#fff" stroke-width="0.8" opacity="0.6"/>')
    a(f'<text x="{CW-18}" y="{CH/2+3}" text-anchor="middle" font-size="6.5" font-weight="bold" fill="#fff">NE&amp;Y</text>')
    a('</g>')
    if new:
        a(f'<rect x="{x-CW/2-8}" y="{y-CH/2-9}" width="36" height="16" rx="3" fill="{TEAL}"/>')
        a(f'<text x="{x-CW/2+10}" y="{y-CH/2+3}" text-anchor="middle" font-size="9" font-weight="bold" fill="#fff">NEW</text>')


def arrow(x1, x2, y, label, colour):
    """A horizontal arrow from x1 to x2 with a label above it."""
    d = 1 if x2 > x1 else -1
    a(f'<line x1="{x1}" y1="{y}" x2="{x2 - d*8}" y2="{y}" stroke="{colour}" stroke-width="2"/>')
    a(f'<path d="M{x2 - d*10} {y-5} L{x2} {y} L{x2 - d*10} {y+5} z" fill="{colour}"/>')
    a(f'<text x="{(x1+x2)/2}" y="{y-5}" text-anchor="middle" font-size="9.5" fill="{colour}">{label}</text>')


for (y, n, head, sub, ask), holds in zip(ROWS, HOLDS):
    # row label
    a(f'<circle cx="52" cy="{y-14}" r="13" fill="{INK}"/>')
    a(f'<text x="52" y="{y-10}" text-anchor="middle" font-size="13" font-weight="bold" fill="#fff">{n}</text>')
    a(f'<text x="74" y="{y-10}" font-size="13" font-weight="bold" fill="{INK}">{head}</text>')
    for i, t in enumerate(sub):
        a(f'<text x="74" y="{y+8 + i*14}" font-size="11" fill="{MUTED}">{t}</text>')
    for hub, (number, note, new) in holds.items():
        notice(COLS[hub], y, number, note, new)
    if ask:
        asker, asked = COLS[ask[0]], COLS[ask[1]]
        left, right = min(asker, asked) + CW/2 + 4, max(asker, asked) - CW/2 - 4
        arrow(right, left, y - 8, "which numbers?", MUTED)
        arrow(left, right, y + 16, "No. 18, sealed", TEAL)
    a(f'<line x1="40" y1="{y+46}" x2="{W-40}" y2="{y+46}" stroke="#e6e8ea" stroke-width="1"/>')

a(f'<text x="{W/2}" y="{H-36}" text-anchor="middle" font-size="12" font-style="italic" fill="{MUTED}">The notice goes one exchange at a time, and keeps NE&amp;Y&apos;s seal all the way: the North West passes it on, but can&apos;t change it.</text>')
a(f'<text x="{W/2}" y="{H-18}" text-anchor="middle" font-size="12" font-style="italic" fill="{MUTED}">Two exchanges, a few minutes, and a hub whose line never meets NE&amp;Y&apos;s knows about Hospital C and the lab system.</text>')

a('</svg>')


def write(svg_text, name="gossip_spread"):
    """Write images/<name>.svg and, if rsvg-convert is installed, a 1600px wide PNG beside it."""
    import os, shutil, subprocess
    images = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "images")
    svg = os.path.join(images, name + ".svg")
    with open(svg, "w") as f:
        f.write(svg_text)
    print("wrote", svg)
    if shutil.which("rsvg-convert"):
        png = os.path.join(images, name + ".png")
        subprocess.run(["rsvg-convert", "-w", "1600", svg, "-o", png], check=True)
        print("wrote", png)
    else:
        print("rsvg-convert not found: PNG not regenerated")


if __name__ == "__main__":
    write("\n".join(o))
