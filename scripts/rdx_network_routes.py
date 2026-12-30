"""Generate images/rdx_network_routes.svg for the ROX introduction (Network aware): the ROX as an interchange
station, with a line to each network it can deliver over. Solid lines run today or are built; dashed ones don't yet."""

INK, MUTED, FAINT = "#1d2b36", "#55636e", "#8a8f94"
BLUE, PURPLE, ORANGE, GREEN, TEAL, GREY = "#0072ce", "#7c2855", "#ed8b00", "#009639", "#00a499", "#8a8f94"

o = []
a = o.append
W, H = 960, 600
a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif">')
a('<title>One station, many lines: the Regional Diagnostic Exchange delivers over whichever network reaches the recipient</title>')
a(f'<rect width="{W}" height="{H}" fill="#fff"/>')
a(f'<text x="{W/2}" y="36" text-anchor="middle" font-size="22" font-weight="bold" fill="{INK}">One station, many lines</text>')
a(f'<text x="{W/2}" y="60" text-anchor="middle" font-size="13" fill="{MUTED}">The laboratory sends once; the ROX puts each order or report on the line that reaches the recipient</text>')

HUB = (420, 320)

def path(d, colour, w=10, dash=None):
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    a(f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{ds}/>')

def station(x, y, title, sub, colour, anchor="start"):
    a(f'<circle cx="{x}" cy="{y}" r="11" fill="#fff" stroke="{colour}" stroke-width="5"/>')
    dx = 22 if anchor == "start" else -22
    a(f'<text x="{x+dx}" y="{y-2}" text-anchor="{anchor}" font-size="15" font-weight="bold" fill="{INK}">{title}</text>')
    a(f'<text x="{x+dx}" y="{y+16}" text-anchor="{anchor}" font-size="12" fill="{MUTED}">{sub}</text>')

# lines out of the interchange: (end, colour, dash, title, subtitle)
lines = [
    ((720, 120), BLUE, None, "Direct", "Trusts connected to this ROX"),
    ((760, 210), PURPLE, None, "Another ROX", "everything it can reach"),
    ((780, 300), ORANGE, None, "NHS England GOMS", "national genomic orders"),
    ((780, 390), GREEN, "4 12", "NPEx", "pathology laboratories"),
    ((760, 480), TEAL, "4 12", "e-RS", "NHS e-Referral Service"),
    ((720, 560), GREY, "4 12", "BaRS", "Booking and Referral Standard"),
]
# dashed lines first, so the running lines are drawn over them; each leaves the ROX at its own height
order = sorted(range(len(lines)), key=lambda i: lines[i][2] is None)
for i in order:
    (x, y), colour, dash, title, sub = lines[i]
    sy = HUB[1] - 40 + i * 16
    sx = HUB[0] + 44
    midx = sx + 70
    path(f"M{sx} {sy} H{midx} C {midx+80} {sy}, {midx+60} {y}, {midx+150} {y} H{x}", colour, w=9, dash=dash)
    station(x, y, title, sub, colour)

# the laboratory's line into the interchange
path(f"M120 {HUB[1]} H{HUB[0]}", INK, w=12)
a(f'<circle cx="120" cy="{HUB[1]}" r="11" fill="#fff" stroke="{INK}" stroke-width="5"/>')
a(f'<text x="120" y="{HUB[1]-30}" text-anchor="middle" font-size="15" font-weight="bold" fill="{INK}">Laboratory</text>')
a(f'<text x="120" y="{HUB[1]+38}" text-anchor="middle" font-size="12" fill="{MUTED}">sends once</text>')
a(f'<text x="120" y="{HUB[1]+54}" text-anchor="middle" font-size="12" fill="{MUTED}">(or a Trust, or another ROX)</text>')

# a train on the laboratory line
tx, ty = 290, HUB[1]
a(f'<g transform="translate({tx-40},{ty-14})">')
a(f'<rect x="0" y="2" width="46" height="24" rx="4" fill="{BLUE}" stroke="{INK}" stroke-width="2"/>')
a('<text x="23" y="19" text-anchor="middle" font-size="11" font-weight="bold" fill="#fff">Report</text>')
a(f'<rect x="50" y="0" width="34" height="28" rx="5" fill="{INK}"/>')
a('</g>')

# the interchange
a(f'<rect x="{HUB[0]-44}" y="{HUB[1]-60}" width="88" height="120" rx="44" fill="#fff" stroke="{INK}" stroke-width="6"/>')
a(f'<text x="{HUB[0]}" y="{HUB[1]-6}" text-anchor="middle" font-size="20" font-weight="bold" fill="{INK}">ROX</text>')
a(f'<text x="{HUB[0]}" y="{HUB[1]+14}" text-anchor="middle" font-size="11" fill="{MUTED}">sets the</text>')
a(f'<text x="{HUB[0]}" y="{HUB[1]+28}" text-anchor="middle" font-size="11" fill="{MUTED}">route</text>')

# key
ky = 120
a(f'<line x1="60" y1="{ky}" x2="110" y2="{ky}" stroke="{INK}" stroke-width="8" stroke-linecap="round"/>')
a(f'<text x="122" y="{ky+4}" font-size="12" fill="{INK}">running or built</text>')
a(f'<line x1="60" y1="{ky+28}" x2="110" y2="{ky+28}" stroke="{FAINT}" stroke-width="8" stroke-linecap="round" stroke-dasharray="4 12"/>')
a(f'<text x="122" y="{ky+32}" font-size="12" fill="{INK}">possible, not connected yet</text>')
a('</svg>')


def write(svg_text, name="rdx_network_routes"):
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
