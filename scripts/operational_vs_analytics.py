"""Generate the handbook diagram images/operational_vs_analytics.svg: the signal box (operational, live) versus the clearing house report (analytics, lagging)."""

INK, MUTED = "#1d2b36", "#55636e"
OPS, ANA, LAG = "#0072ce", "#7c2855", "#ed8b00"
PANEL, TRACK, LIT, RED = "#14181c", "#4a535c", "#ffcc00", "#ff5a5a"
MONO = 'font-family="Menlo, Consolas, monospace"'

o = []
a = o.append
W, H = 960, 670
a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif">')
a('<title>Operational versus analytics: the signal box shows where things are now; the clearing house report shows how the network performed</title>')
a(f'<rect width="{W}" height="{H}" fill="#fff"/>')
a(f'<text x="480" y="36" text-anchor="middle" font-size="22" font-weight="bold" fill="{INK}">Two views of the same railway</text>')
a(f'<text x="480" y="60" text-anchor="middle" font-size="13" fill="{MUTED}">The signal box asks "where is it now?"; the clearing house asks "how did it go?"</text>')


def panel_frame(x, y, w, h, colour, title):
    a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#fff" stroke="{colour}" stroke-width="3"/>')
    a(f'<rect x="{x}" y="{y}" width="{w}" height="32" rx="10" fill="{colour}"/>')
    a(f'<rect x="{x}" y="{y + 22}" width="{w}" height="10" fill="{colour}"/>')
    a(f'<text x="{x + w / 2}" y="{y + 22}" text-anchor="middle" font-size="14" font-weight="bold" fill="#fff">{title}</text>')


def facts(x, y, rows, chip_text, chip_colour):
    for i, (k, v) in enumerate(rows):
        yy = y + i * 34
        a(f'<text x="{x}" y="{yy}" font-size="11" font-weight="bold" fill="{MUTED}">{k}</text>')
        for j, line in enumerate(v):
            a(f'<text x="{x + 78}" y="{yy + j * 14}" font-size="11" fill="{INK}">{line}</text>')
    yy = y + len(rows) * 34 - 6
    w = 8 + 6.6 * len(chip_text)
    a(f'<rect x="{x}" y="{yy}" width="{w}" height="22" rx="11" fill="{chip_colour}"/>')
    a(f'<text x="{x + w / 2}" y="{yy + 15}" text-anchor="middle" font-size="11" font-weight="bold" fill="#fff">{chip_text}</text>')


# --- operational panel: a signal box track diagram -----------------------------
LX, PY, PW, PH = 40, 84, 430, 345
panel_frame(LX, PY, PW, PH, OPS, "Operational: the signal box")
SX, SY, SW, SH = LX + 18, PY + 46, PW - 36, 150
a(f'<rect x="{SX}" y="{SY}" width="{SW}" height="{SH}" rx="6" fill="{PANEL}"/>')
# two running lines with a crossover and a branch to the depot
for yy in (SY + 52, SY + 100):
    a(f'<line x1="{SX + 14}" y1="{yy}" x2="{SX + SW - 14}" y2="{yy}" stroke="{TRACK}" stroke-width="5"/>')
a(f'<line x1="{SX + 150}" y1="{SY + 52}" x2="{SX + 200}" y2="{SY + 100}" stroke="{TRACK}" stroke-width="5"/>')
a(f'<line x1="{SX + 300}" y1="{SY + 100}" x2="{SX + 340}" y2="{SY + 130}" stroke="{TRACK}" stroke-width="5"/>')
# lit (occupied) sections
a(f'<line x1="{SX + 60}" y1="{SY + 52}" x2="{SX + 140}" y2="{SY + 52}" stroke="{LIT}" stroke-width="5"/>')
a(f'<line x1="{SX + 230}" y1="{SY + 100}" x2="{SX + 290}" y2="{SY + 100}" stroke="{LIT}" stroke-width="5"/>')
a(f'<line x1="{SX + 300}" y1="{SY + 52}" x2="{SX + 350}" y2="{SY + 52}" stroke="{RED}" stroke-width="5"/>')
# station labels
for x, t in [(SX + 30, "Hospital"), (SX + 175, "Hub"), (SX + 270, "Lab"), (SX + 355, "Depot")]:
    a(f'<text x="{x}" y="{SY + 22}" text-anchor="middle" font-size="10" fill="#c9d1d9">{t}</text>')
# train describers (what is where)
for x, y, t in [(SX + 100, SY + 36, "ORD 4471"), (SX + 260, SY + 84, "SPM 2093"), (SX + 325, SY + 36, "ORD 4468")]:
    a(f'<rect x="{x - 30}" y="{y - 11}" width="60" height="15" rx="2" fill="#000" stroke="{TRACK}"/>')
    a(f'<text x="{x}" y="{y}" text-anchor="middle" font-size="10" fill="{LIT}" {MONO}>{t}</text>')
a(f'<text x="{SX + SW - 12}" y="{SY + 66}" text-anchor="end" font-size="9" fill="{RED}">held: specimen rejected</text>')
a(f'<text x="{SX + SW / 2}" y="{SY + SH - 8}" text-anchor="middle" font-size="9" fill="#8b949e">illustrative</text>')
facts(LX + 18, SY + SH + 26, [
    ("Question", ["Where is this patient's order or specimen now?"]),
    ("Fed by", ["Live events, and the clinical repositories:", "regional shared care records, Single Patient Record"]),
    ("Used by", ["Clinicians, hubs, pathway coordinators"]),
], "Live: seconds to minutes", OPS)

# --- analytics panel: the clearing house report ---------------------------------
RX = 490
panel_frame(RX, PY, PW, PH, ANA, "Analytics: the clearing house")
CX, CY, CW, CH = RX + 18, PY + 46, PW - 36, 150
a(f'<rect x="{CX}" y="{CY}" width="{CW}" height="{CH}" rx="6" fill="#faf6f8" stroke="#e6d5de"/>')
a(f'<text x="{CX + 12}" y="{CY + 18}" font-size="11" font-weight="bold" fill="{INK}">Turnaround time by week</text>')
base = CY + CH - 22
a(f'<line x1="{CX + 30}" y1="{base}" x2="{CX + CW - 14}" y2="{base}" stroke="{MUTED}" stroke-width="1.5"/>')
a(f'<line x1="{CX + 30}" y1="{CY + 28}" x2="{CX + 30}" y2="{base}" stroke="{MUTED}" stroke-width="1.5"/>')
heights = [52, 58, 49, 61, 55, 96, 63, 54, 50, 57]
bw = (CW - 60) / len(heights)
for i, h in enumerate(heights):
    x = CX + 38 + i * bw
    colour = RED if h > 90 else ANA
    a(f'<rect x="{x:.1f}" y="{base - h}" width="{bw - 8:.1f}" height="{h}" fill="{colour}" opacity="{1 if h > 90 else 0.75}"/>')
bx = CX + 38 + 5 * bw + (bw - 8) / 2
a(f'<text x="{bx:.1f}" y="{base - 102}" text-anchor="middle" font-size="9" fill="{RED}">blockage</text>')
a(f'<text x="{CX + CW / 2}" y="{base + 15}" text-anchor="middle" font-size="9" fill="{MUTED}">weeks (illustrative)</text>')
facts(RX + 18, CY + CH + 26, [
    ("Question", ["Where are the blockages? How has the network performed?"]),
    ("Fed by", ["Central registers that take copies:", "Federated Data Platform, OMOP, NDRS"]),
    ("Used by", ["Managers, planners, registries, researchers,", "machine learning in the health sciences"]),
], "Lags: hours to days (overnight ETL)", LAG)

# --- the flow underneath ------------------------------------------------------
FY = 505


def box(x, w, title, sub, colour):
    a(f'<rect x="{x}" y="{FY}" width="{w}" height="54" rx="8" fill="#fff" stroke="{colour}" stroke-width="2.5"/>')
    a(f'<text x="{x + w / 2}" y="{FY + 23}" text-anchor="middle" font-size="12" font-weight="bold" fill="{INK}">{title}</text>')
    a(f'<text x="{x + w / 2}" y="{FY + 40}" text-anchor="middle" font-size="10" fill="{MUTED}">{sub}</text>')


def arrow(x1, x2, y, colour, label=None):
    a(f'<line x1="{x1}" y1="{y}" x2="{x2 - 8}" y2="{y}" stroke="{colour}" stroke-width="2.5"/>')
    a(f'<path d="M{x2 - 10} {y - 6} L{x2} {y} L{x2 - 10} {y + 6} z" fill="{colour}"/>')
    if label:
        a(f'<text x="{(x1 + x2) / 2}" y="{y - 8}" text-anchor="middle" font-size="10" fill="{colour}">{label}</text>')


box(40, 190, "The running line", "events as they happen", OPS)
box(280, 210, "Depots", "clinical data repositories", OPS)
box(690, 230, "Central registers", "FDP, OMOP, NDRS", ANA)
arrow(230, 280, FY + 27, OPS)
arrow(490, 690, FY + 27, LAG, "copies: overnight ETL")
# moon for overnight
a(f'<circle cx="590" cy="{FY + 46}" r="9" fill="{LAG}"/><circle cx="594" cy="{FY + 43}" r="8" fill="#fff"/>')
# brackets
a(f'<line x1="40" y1="{FY + 66}" x2="490" y2="{FY + 66}" stroke="{OPS}" stroke-width="2"/>')
a(f'<text x="265" y="{FY + 82}" text-anchor="middle" font-size="11" font-weight="bold" fill="{OPS}">Software engineering: live</text>')
a(f'<line x1="690" y1="{FY + 66}" x2="920" y2="{FY + 66}" stroke="{ANA}" stroke-width="2"/>')
a(f'<text x="805" y="{FY + 82}" text-anchor="middle" font-size="11" font-weight="bold" fill="{ANA}">Data engineering: afterwards</text>')
# the shortcut: closer to real time
a(f'<path d="M135 {FY} C 135 {FY - 44}, 805 {FY - 44}, 805 {FY - 4}" fill="none" stroke="{LAG}" stroke-width="2.5" stroke-dasharray="7 5"/>')
a(f'<path d="M799 {FY - 12} L805 {FY - 2} L811 {FY - 12}" fill="none" stroke="{LAG}" stroke-width="2.5"/>')
a(f'<rect x="300" y="{FY - 46}" width="360" height="18" fill="#fff"/>')
a(f'<text x="480" y="{FY - 33}" text-anchor="middle" font-size="11" font-weight="bold" fill="{LAG}">Closer to real time: feed the registers from the network\'s events</text>')

a(f'<text x="480" y="{H - 34}" text-anchor="middle" font-size="13" font-weight="bold" fill="{INK}">Use the signal box for "where is it now?" and the clearing house for "how did it go?"</text>')
a(f'<text x="480" y="{H - 14}" text-anchor="middle" font-size="11" fill="{MUTED}">Analytics can move closer to real time by building in features of the operational network: events, agreed identifiers, the telegraph.</text>')

a('</svg>')


def write(svg_text, name="operational_vs_analytics"):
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
