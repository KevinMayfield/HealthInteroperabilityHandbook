"""Generate the handbook diagram images/gossip_notices.svg for chapter 1 (A new station, or a train that no longer stops)."""

INK, MUTED, FAINT = "#1d2b36", "#55636e", "#8a8f94"
TEAL, BLUE, GREY = "#00a499", "#0072ce", "#c9ccd0"
RED, SEAL = "#da291c", "#a4161a"
PAPER, PAPER_LINE, PAPER_INK = "#f7f1e1", "#d8ccae", "#3b2f1e"
SERIF = "Georgia, 'Times New Roman', serif"

o = []
a = o.append
a('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 720" font-family="Helvetica, Arial, sans-serif">')
a('<title>A new station, or a train that no longer stops: each hub prints and seals its own numbered notices, and every hub passes on every notice it holds</title>')
a('<rect width="960" height="720" fill="#fff"/>')
a(f'<text x="480" y="36" text-anchor="middle" font-size="22" font-weight="bold" fill="{INK}">A new station, or a train that no longer stops</text>')
a(f'<text x="480" y="60" text-anchor="middle" font-size="13" fill="{MUTED}">Each hub prints and seals notices of its own changes; every hub passes on every notice it holds (illustrative)</text>')

NW, NEY = (300, 235), (680, 235)
NHSE = (300, 420)
HA, HB = (95, 150), (95, 320)
HC, LAB = (880, 140), (880, 330)
GOSH = (95, 420)


def line(p, q, colour, dash=None, w=10):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    a(f'<line x1="{p[0]}" y1="{p[1]}" x2="{q[0]}" y2="{q[1]}" stroke="{colour}" stroke-width="{w}" stroke-linecap="round"{d}/>')


def path(d, colour, dash=None, w=10):
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    a(f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="{w}" stroke-linecap="round"{ds}/>')


# local lines
path(f"M{HA[0]} {HA[1]} C 200 {HA[1]}, 230 {NW[1]-20}, {NW[0]} {NW[1]}", INK, w=8)
path(f"M{HB[0]} {HB[1]} C 200 {HB[1]}, 230 {NW[1]+20}, {NW[0]} {NW[1]}", INK, w=8)
path(f"M{NEY[0]} {NEY[1]} C 760 {NEY[1]}, 790 {HC[1]}, {HC[0]} {HC[1]}", TEAL, w=8)
path(f"M{NEY[0]} {NEY[1]} C 760 {NEY[1]}, 790 {LAB[1]}, {LAB[0]} {LAB[1]}", GREY, dash="14 8", w=8)
line(NHSE, GOSH, INK, w=8)
# the Transpennine main line
line(NW, NEY, BLUE)
a(f'<text x="490" y="228" text-anchor="middle" font-size="11" font-weight="bold" fill="{BLUE}">the Transpennine link</text>')
# North West reads NHS England's directory
a(f'<line x1="{NW[0]}" y1="{NW[1]+58}" x2="{NHSE[0]}" y2="{NHSE[1]-52}" stroke="{MUTED}" stroke-width="2" stroke-dasharray="5 4"/>')
a(f'<path d="M{NW[0]-6} {NHSE[1]-60} L{NW[0]} {NHSE[1]-50} L{NW[0]+6} {NHSE[1]-60}" fill="none" stroke="{MUTED}" stroke-width="2"/>')
a(f'<text x="{NW[0]-12}" y="{NW[1]+86}" text-anchor="end" font-size="11" fill="{MUTED}">reads North Thames&apos;s</text>')
a(f'<text x="{NW[0]-12}" y="{NW[1]+100}" text-anchor="end" font-size="11" fill="{MUTED}">timetable from NHS England</text>')


def station(p, name, sub, colour, dy=40, anchor="middle", dx=0):
    a(f'<circle cx="{p[0]}" cy="{p[1]}" r="15" fill="#fff" stroke="{colour}" stroke-width="5"/>')
    a(f'<text x="{p[0]+dx}" y="{p[1] + dy}" text-anchor="{anchor}" font-size="13" font-weight="bold" fill="{INK}">{name}</text>')
    a(f'<text x="{p[0]+dx}" y="{p[1] + dy + 16}" text-anchor="{anchor}" font-size="11" fill="{MUTED}">{sub}</text>')


station(HA, "Hospital A", "North West", INK, dy=-44)
station(HB, "Hospital B", "North West", INK)
station(HC, "Hospital C", "a new station: now served", TEAL, dy=-44)
station(LAB, "Lab system", "no longer stops: upgrade", GREY)
# the suspended station: a cross through it
for d in ((-9, -9, 9, 9), (-9, 9, 9, -9)):
    a(f'<line x1="{LAB[0]+d[0]}" y1="{LAB[1]+d[1]}" x2="{LAB[0]+d[2]}" y2="{LAB[1]+d[3]}" stroke="{RED}" stroke-width="4" stroke-linecap="round"/>')
station(GOSH, "GOSH", "on North Thames&apos;s line? Now known", INK, dy=40, anchor="start", dx=-30)
# NEW tag on Hospital C
a(f'<rect x="{HC[0]-62}" y="{HC[1]-10}" width="36" height="20" rx="3" fill="{TEAL}"/>')
a(f'<text x="{HC[0]-44}" y="{HC[1]+4}" text-anchor="middle" font-size="11" font-weight="bold" fill="#fff">NEW</text>')


def signal_box(p, title, sub):
    hx, hy = p
    a(f'<rect x="{hx-34}" y="{hy-30}" width="68" height="52" rx="3" fill="#fff" stroke="{INK}" stroke-width="4"/>')
    a(f'<path d="M{hx-42} {hy-28} L{hx} {hy-58} L{hx+42} {hy-28} z" fill="{INK}"/>')
    for wx in (hx-24, hx-6, hx+12):
        a(f'<rect x="{wx}" y="{hy-20}" width="12" height="14" fill="#ffcc00" stroke="{INK}" stroke-width="1.5"/>')
    a(f'<text x="{hx}" y="{hy+12}" text-anchor="middle" font-size="10" font-weight="bold" fill="{INK}">HUB</text>')
    a(f'<text x="{hx}" y="{hy-70}" text-anchor="middle" font-size="13" font-weight="bold" fill="{INK}">{title}</text>')
    a(f'<text x="{hx}" y="{hy+42}" text-anchor="middle" font-size="11" fill="{MUTED}">{sub}</text>')


signal_box(NW, "North West hub", "prints its own notices")
signal_box(NEY, "NE&amp;Y hub", "prints its own notices")

# NHS England: a ticket office, not a hub
tx, ty = NHSE
a(f'<rect x="{tx-46}" y="{ty-34}" width="92" height="60" rx="3" fill="#fff" stroke="{INK}" stroke-width="4"/>')
a(f'<rect x="{tx-40}" y="{ty-28}" width="80" height="16" fill="{INK}"/>')
a(f'<text x="{tx}" y="{ty-16}" text-anchor="middle" font-size="10" font-weight="bold" fill="#fff" letter-spacing="1">TICKETS</text>')
for wx in (tx-30, tx+6):
    a(f'<rect x="{wx}" y="{ty-4}" width="24" height="20" fill="#ffcc00" stroke="{INK}" stroke-width="1.5"/>')
a(f'<text x="{tx+60}" y="{ty-6}" font-size="13" font-weight="bold" fill="{INK}">NHS England · GOMS</text>')
a(f'<text x="{tx+60}" y="{ty+10}" font-size="11" fill="{MUTED}">North Thames&apos;s ticket office: no hub of its own</text>')


def notice(x, y, title, lines, seal, arrow):
    """A sealed, numbered notice centred on (x, y), travelling in the direction of arrow (-1 left, 1 right)."""
    w, h = 184, 58
    a(f'<g transform="translate({x - w/2},{y - h/2})">')
    a(f'<rect x="0" y="0" width="{w}" height="{h}" rx="3" fill="{PAPER}" stroke="{PAPER_LINE}" stroke-width="2"/>')
    a(f'<text x="10" y="17" font-size="11" font-weight="bold" fill="{PAPER_INK}" font-family="{SERIF}">{title}</text>')
    for i, t in enumerate(lines):
        a(f'<text x="10" y="{32 + i*13}" font-size="10" fill="{PAPER_INK}">{t}</text>')
    a(f'<circle cx="{w-18}" cy="{h/2}" r="14" fill="{SEAL}"/>')
    a(f'<circle cx="{w-18}" cy="{h/2}" r="10" fill="none" stroke="#fff" stroke-width="0.8" opacity="0.6"/>')
    a(f'<text x="{w-18}" y="{h/2+3}" text-anchor="middle" font-size="7" font-weight="bold" fill="#fff">{seal}</text>')
    a('</g>')
    ax = x + arrow * (w/2 + 8)
    a(f'<path d="M{ax} {y-7} L{ax + arrow*12} {y} L{ax} {y+7} z" fill="{PAPER_INK}"/>')


notice(490, 160, "NE&amp;Y · No. 18", ["Hospital C now served", "Lab system no longer stops"], "NE&amp;Y", -1)
notice(490, 300, "North Thames · No. 5", ["GOSH is on this line", "(from NHS England)"], "NW", 1)
a(f'<text x="490" y="352" text-anchor="middle" font-size="11" fill="{MUTED}">passed on with North West No. 42</text>')

# the notice board: what every hub holds after a few exchanges
X0, Y0, W, H = 60, 500, 840, 196
a(f'<rect x="{X0}" y="{Y0}" width="{W}" height="{H}" rx="6" fill="{PAPER}" stroke="{PAPER_LINE}" stroke-width="2"/>')
a(f'<text x="{X0+22}" y="{Y0+30}" font-size="15" font-weight="bold" fill="{PAPER_INK}" font-family="{SERIF}" letter-spacing="1">NOTICES HELD AT EVERY HUB</text>')
a(f'<text x="{X0+W-22}" y="{Y0+30}" text-anchor="end" font-size="13" font-style="italic" fill="{PAPER_INK}" font-family="{SERIF}">or, today, Endpoint sets by gossip</text>')
a(f'<line x1="{X0+20}" y1="{Y0+42}" x2="{X0+W-20}" y2="{Y0+42}" stroke="{PAPER_INK}" stroke-width="1.5"/>')
cols = [X0+22, X0+190, X0+300, X0+470]
heads = ["Line", "Notice", "Sealed by", "Latest change"]
for x, h in zip(cols, heads):
    a(f'<text x="{x}" y="{Y0+64}" font-size="12" font-weight="bold" fill="{PAPER_INK}">{h}</text>')
a(f'<line x1="{X0+20}" y1="{Y0+74}" x2="{X0+W-20}" y2="{Y0+74}" stroke="{PAPER_LINE}" stroke-width="1"/>')
rows = [
    (INK, "North West", "No. 42", "North West hub", "unchanged, reconfirmed a few minutes ago"),
    (TEAL, "North East and Yorkshire", "No. 18", "NE&amp;Y hub", "Hospital C now served; lab system no longer stops"),
    ("#fff", "North Thames", "No. 5", "North West hub", "GOSH confirmed, read from NHS England"),
]
for i, (c, *cells) in enumerate(rows):
    y = Y0 + 98 + i * 30
    a(f'<circle cx="{X0+28}" cy="{y-4}" r="6" fill="{c}" stroke="{INK}" stroke-width="1.5"/>')
    for j, (x, t) in enumerate(zip(cols, cells)):
        a(f'<text x="{x + (18 if j == 0 else 0)}" y="{y}" font-size="12" fill="{PAPER_INK}">{t}</text>')
    a(f'<line x1="{X0+20}" y1="{y+11}" x2="{X0+W-20}" y2="{y+11}" stroke="{PAPER_LINE}" stroke-width="1"/>')
a(f'<text x="{X0+22}" y="{Y0+H-12}" font-size="11" font-style="italic" fill="{MUTED}">A higher number replaces the old notice. NE&amp;Y has no line to NHS England, yet holds North Thames&apos;s notice, passed on by the North West.</text>')

a('</svg>')


def write(svg_text, name="gossip_notices"):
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
