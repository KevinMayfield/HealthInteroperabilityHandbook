"""Generate the handbook diagram images/directory_services_routing.svg for chapter 1 (Which station takes which train)."""

INK, MUTED, FAINT = "#1d2b36", "#55636e", "#8a8f94"
TEAL, BLUE, GREY = "#00a499", "#0072ce", "#c9ccd0"
PAPER, PAPER_LINE, PAPER_INK = "#f7f1e1", "#d8ccae", "#3b2f1e"

o = []
a = o.append
a('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 640" font-family="Helvetica, Arial, sans-serif">')
a('<title>Which station takes which train: a directory service routes each order to the lab that accepts it</title>')
a('<rect width="960" height="640" fill="#fff"/>')
a(f'<text x="480" y="36" text-anchor="middle" font-size="22" font-weight="bold" fill="{INK}">Which station takes which train</text>')
a(f'<text x="480" y="60" text-anchor="middle" font-size="13" fill="{MUTED}">The hub looks up each order in the directory and sets the route to the lab that accepts it (illustrative)</text>')

HUB = (380, 235)
A, B = (110, 150), (110, 320)
LIV, MAN, LEE = (850, 130), (850, 235), (850, 340)

def line(p, q, colour, dash=None, w=10):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    a(f'<line x1="{p[0]}" y1="{p[1]}" x2="{q[0]}" y2="{q[1]}" stroke="{colour}" stroke-width="{w}" stroke-linecap="round"{d}/>')

def path(d, colour, dash=None, w=10):
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    a(f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="{w}" stroke-linecap="round"{ds}/>')

# running lines: hospitals to hub
path(f"M{A[0]} {A[1]} C 230 {A[1]}, 280 {HUB[1]-20}, {HUB[0]} {HUB[1]}", INK, w=8)
path(f"M{B[0]} {B[1]} C 230 {B[1]}, 280 {HUB[1]+20}, {HUB[0]} {HUB[1]}", INK, w=8)
# routes set by the hub
path(f"M{HUB[0]} {HUB[1]} C 520 {HUB[1]}, 620 {LIV[1]}, {LIV[0]} {LIV[1]}", TEAL)
line(HUB, MAN, BLUE)
path(f"M{HUB[0]} {HUB[1]} C 520 {HUB[1]}, 620 {LEE[1]}, {LEE[0]} {LEE[1]}", GREY, dash="14 8")

def train(x, y, colour, label):
    """Small locomotive pulling one labelled wagon, centred on (x, y)."""
    a(f'<g transform="translate({x - 52},{y - 15})">')
    a(f'<rect x="0" y="4" width="50" height="22" rx="4" fill="{colour}" stroke="{INK}" stroke-width="2"/>')
    a(f'<text x="25" y="20" text-anchor="middle" font-size="11" font-weight="bold" fill="#fff">{label}</text>')
    a(f'<rect x="54" y="0" width="44" height="26" rx="4" fill="{INK}"/>')
    a(f'<rect x="80" y="4" width="12" height="9" rx="1" fill="#fff"/>')
    a(f'<line x1="50" y1="15" x2="54" y2="15" stroke="{INK}" stroke-width="2"/>')
    for cx in (12, 38, 66, 88):
        a(f'<circle cx="{cx}" cy="29" r="4" fill="#fff" stroke="{INK}" stroke-width="2"/>')
    a('</g>')

train(225, 172, TEAL, "R210")
train(225, 298, BLUE, "R210")
train(640, 168, TEAL, "R210")
train(640, 235, BLUE, "R210")

def station(p, name, sub, colour, sub_colour=MUTED, dy=40):
    a(f'<circle cx="{p[0]}" cy="{p[1]}" r="15" fill="#fff" stroke="{colour}" stroke-width="5"/>')
    a(f'<text x="{p[0]}" y="{p[1] + dy}" text-anchor="middle" font-size="13" font-weight="bold" fill="{INK}">{name}</text>')
    a(f'<text x="{p[0]}" y="{p[1] + dy + 16}" text-anchor="middle" font-size="11" fill="{sub_colour}">{sub}</text>')

station(A, "Hospital A", "Cheshire and Mersey", INK, dy=-46)
station(B, "Hospital B", "Lancashire", INK)

# labs, label to the left-below to keep inside the frame
def lab(p, name, sub, colour, dash=False):
    a(f'<circle cx="{p[0]}" cy="{p[1]}" r="16" fill="{colour}" stroke="{INK}" stroke-width="3"/>')
    a(f'<text x="{p[0]}" y="{p[1] - 26}" text-anchor="middle" font-size="13" font-weight="bold" fill="{INK}">{name}</text>')
    a(f'<text x="{p[0]}" y="{p[1] + 32}" text-anchor="middle" font-size="11" fill="{MUTED}">{sub}</text>')

lab(LIV, "Liverpool · StarLIMS", "R210 from Cheshire and Mersey", TEAL)
lab(MAN, "Manchester · iGene", "R210 from the rest of the North West", BLUE)
lab(LEE, "Leeds GLH", "tests it runs for the whole North", "#fff")

# the hub as a signal box
hx, hy = HUB
a(f'<rect x="{hx-34}" y="{hy-30}" width="68" height="52" rx="3" fill="#fff" stroke="{INK}" stroke-width="4"/>')
a(f'<path d="M{hx-42} {hy-28} L{hx} {hy-58} L{hx+42} {hy-28} z" fill="{INK}"/>')
for wx in (hx-24, hx-6, hx+12):
    a(f'<rect x="{wx}" y="{hy-20}" width="12" height="14" fill="#ffcc00" stroke="{INK}" stroke-width="1.5"/>')
a(f'<text x="{hx}" y="{hy+12}" text-anchor="middle" font-size="10" font-weight="bold" fill="{INK}">HUB</text>')
a(f'<text x="{hx}" y="{hy-70}" text-anchor="middle" font-size="13" font-weight="bold" fill="{INK}">North West hub</text>')
a(f'<text x="{hx}" y="{hy+46}" text-anchor="middle" font-size="11" fill="{MUTED}">the signal box sets the points</text>')

# lookup to the directory
a(f'<line x1="{hx}" y1="{hy+56}" x2="{hx}" y2="400" stroke="{MUTED}" stroke-width="2" stroke-dasharray="5 4"/>')
a(f'<path d="M{hx-6} 392 L{hx} 402 L{hx+6} 392" fill="none" stroke="{MUTED}" stroke-width="2"/>')
a(f'<rect x="{hx+8}" y="330" width="250" height="40" rx="4" fill="#fff"/>')
a(f'<text x="{hx+12}" y="346" font-size="11" fill="{MUTED}">looks up the test code and the</text>')
a(f'<text x="{hx+12}" y="361" font-size="11" fill="{MUTED}">requesting organisation</text>')

# the directory as a handbook-of-stations page
X0, Y0, W, H = 60, 408, 840, 206
a(f'<rect x="{X0}" y="{Y0}" width="{W}" height="{H}" rx="6" fill="{PAPER}" stroke="{PAPER_LINE}" stroke-width="2"/>')
a(f'<text x="{X0+22}" y="{Y0+30}" font-size="15" font-weight="bold" fill="{PAPER_INK}" font-family="Georgia, \'Times New Roman\', serif" letter-spacing="1">HANDBOOK OF STATIONS</text>')
a(f'<text x="{X0+W-22}" y="{Y0+30}" text-anchor="end" font-size="13" font-style="italic" fill="{PAPER_INK}" font-family="Georgia, \'Times New Roman\', serif">or, today, a directory service</text>')
a(f'<line x1="{X0+20}" y1="{Y0+42}" x2="{X0+W-20}" y2="{Y0+42}" stroke="{PAPER_INK}" stroke-width="1.5"/>')
cols = [X0+22, X0+250, X0+420, X0+640]
heads = ["Lab (lab system)", "Tests accepted", "Orders from", "How to reach it"]
for x, h in zip(cols, heads):
    a(f'<text x="{x}" y="{Y0+64}" font-size="12" font-weight="bold" fill="{PAPER_INK}">{h}</text>')
a(f'<line x1="{X0+20}" y1="{Y0+74}" x2="{X0+W-20}" y2="{Y0+74}" stroke="{PAPER_LINE}" stroke-width="1"/>')
rows = [
    (TEAL, "Liverpool · StarLIMS", "R210", "Cheshire and Mersey", "HL7 v2 via the hub"),
    (BLUE, "Manchester · iGene", "R210 and others", "North West", "HL7 v2 via the hub"),
    ("#fff", "Leeds GLH", "Tests it runs for the North", "Anywhere in the North", "HL7 v2 via the hub"),
]
for i, (c, *cells) in enumerate(rows):
    y = Y0 + 98 + i * 30
    a(f'<circle cx="{X0+28}" cy="{y-4}" r="6" fill="{c}" stroke="{INK}" stroke-width="1.5"/>')
    for j, (x, t) in enumerate(zip(cols, cells)):
        a(f'<text x="{x + (18 if j == 0 else 0)}" y="{y}" font-size="12" fill="{PAPER_INK}">{t}</text>')
    a(f'<line x1="{X0+20}" y1="{y+11}" x2="{X0+W-20}" y2="{y+11}" stroke="{PAPER_LINE}" stroke-width="1"/>')
a(f'<text x="{X0+22}" y="{Y0+H-12}" font-size="11" font-style="italic" fill="{MUTED}">Same test, different destination: the route depends on where the order comes from. Test assignments shown are examples.</text>')

a('</svg>')

def write(svg_text, name="directory_services_routing"):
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
