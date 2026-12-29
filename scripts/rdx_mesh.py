"""Generate images/rdx_mesh.svg for the RDX introduction (A genomic NPEx): RDXs drawn as the routers of a mesh
network, after the wireless mesh network (https://en.wikipedia.org/wiki/Wireless_mesh_network). Each RDX is a
router; Trusts and laboratories are its clients; the routers link to each other, so a message can hop from router to
router, by more than one path; some routers are gateways to national services, and Lancashire and South Cumbria
Pathology's to NPEx. An NHS Trust can run its own RDX, with its EPR and EDMS connected locally. L&SC Pathology,
Nottingham, the NHS Trust and the fourth region are illustrative."""

INK, MUTED, FAINT = "#1d2b36", "#55636e", "#8a8f94"
NW, NEY, EM, OTHER = "#0072ce", "#009639", "#7c2855", "#6b7680"
MESH, ROUTE, NATIONAL = "#b8bec4", "#ed8b00", "#1d2b36"
CLIENT_FILL = "#f4f6f8"

o = []
a = o.append
W, H = 960, 920
DY = 130  # the mesh sits below the national services band
LSC = "#00a499"
TRUST = "#330072"
a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif">')
a('<title>A mesh of Regional Diagnostic Exchanges: each RDX is a router, Trusts and laboratories are its clients, and messages hop between routers</title>')
a(f'<rect width="{W}" height="{H}" fill="#fff"/>')
a(f'<text x="{W/2}" y="36" text-anchor="middle" font-size="22" font-weight="bold" fill="{INK}">A mesh of exchanges</text>')
a(f'<text x="{W/2}" y="60" text-anchor="middle" font-size="13" fill="{MUTED}">Each RDX is a router: its Trusts and laboratories connect only to it, and the RDXs connect to each other</text>')

R = {  # routers, in the mesh's coordinates (shifted down by DY): centre, colour, name
    "lsc": ((140, 190), LSC, "L&amp;SC Pathology*"),
    "nw": ((330, 400), NW, "NW Genomics"),
    "ney": ((600, 210), NEY, "Leeds GLH"),
    "em": ((600, 470), EM, "Nottingham*"),
    "oth": ((840, 345), OTHER, "Another region*"),
    "trust": ((360, 650), TRUST, "An NHS Trust*"),
}


def line(p, q, colour, w=6, dash=None, opacity=1):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    a(f'<line x1="{p[0]}" y1="{p[1]}" x2="{q[0]}" y2="{q[1]}" stroke="{colour}" stroke-width="{w}" '
      f'stroke-linecap="round" opacity="{opacity}"{d}/>')


def client(x, y, label, colour, anchor_to):
    line((x, y), anchor_to, colour, w=2, dash="3 5")
    tw = 7.2 * len(label.replace("&amp;", "&")) + 20
    a(f'<rect x="{x - tw/2}" y="{y - 14}" width="{tw}" height="28" rx="6" fill="{CLIENT_FILL}" stroke="{colour}" stroke-width="1.5"/>')
    a(f'<text x="{x}" y="{y + 4}" text-anchor="middle" font-size="12" fill="{INK}">{label}</text>')


# national services and pathology networks: the "internet" of the mesh, reached through gateway RDXs
a(f'<rect x="30" y="78" width="{W-60}" height="124" rx="14" fill="#f4f6f8"/>')
a(f'<text x="46" y="98" font-size="13" font-weight="bold" fill="{INK}">National services and pathology networks</text>')
boxes = [
    ("Pathology Networks", "NPEx (not yet)", "6 5"),
    ("GOMS", "national genomic orders", None),
    ("Genomics England", "referral, report, consent", None),
    ("Single Patient Record", "UGR: final genomic reports", None),
]
bw, gap, bx = 208, 12, 46
for i, (name, sub, dash) in enumerate(boxes):
    x = bx + i * (bw + gap)
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    a(f'<rect x="{x}" y="110" width="{bw}" height="76" rx="10" fill="#fff" stroke="{NATIONAL}" stroke-width="2"{ds}/>')
    a(f'<text x="{x + bw/2}" y="142" text-anchor="middle" font-size="14" font-weight="bold" fill="{INK}">{name}</text>')
    a(f'<text x="{x + bw/2}" y="162" text-anchor="middle" font-size="11" fill="{MUTED}">{sub}</text>')

a(f'<g transform="translate(0,{DY})">')
# mesh links between routers (drawn first, under everything)
for u, v in [("lsc", "nw"), ("lsc", "ney"), ("nw", "ney"), ("nw", "em"), ("ney", "em"), ("ney", "oth"), ("em", "oth"), ("trust", "nw"), ("trust", "em")]:
    line(R[u][0], R[v][0], MESH, w=10)

# gateways, drawn over the mesh links: L&SC Pathology to NPEx (not yet), NW and Leeds to the national services
TOP = 202 - DY  # the band's bottom edge, in the mesh's coordinates
for key, dash, w in [("lsc", "4 6", 3), ("nw", "10 6", 4), ("ney", "10 6", 4)]:
    (rx, ry) = R[key][0]
    line((rx, TOP), (rx, ry - 42), NATIONAL, w=w, dash=dash)
a(f'<text x="{R["lsc"][0][0] + 8}" y="{TOP + 26}" font-size="11" font-weight="bold" fill="{INK}">NPEx gateway</text>')
a(f'<text x="{R["lsc"][0][0] + 8}" y="{TOP + 40}" font-size="11" fill="{MUTED}">(not yet)</text>')
a(f'<text x="{R["nw"][0][0] + 8}" y="{TOP + 26}" font-size="11" font-weight="bold" fill="{INK}">gateway</text>')
a(f'<text x="{R["ney"][0][0] + 8}" y="{TOP + 26}" font-size="11" font-weight="bold" fill="{INK}">gateway</text>')

# the highlighted route: an NW laboratory's report for Derby, NW -> Nottingham -> Derby
DERBY = (770, 615)
LAB = (175, 575)
line(LAB, R["nw"][0], ROUTE, w=7)
line(R["nw"][0], R["em"][0], ROUTE, w=7)
line(R["em"][0], DERBY, ROUTE, w=7)


# another path, if a link is down: NW -> Leeds -> Nottingham, drawn beside the mesh links
def offset(p, q, d):
    import math
    dx, dy = q[0] - p[0], q[1] - p[1]
    n = math.hypot(dx, dy)
    ox, oy = -dy / n * d, dx / n * d
    return (p[0] + ox, p[1] + oy), (q[0] + ox, q[1] + oy)


p1, q1 = offset(R["nw"][0], R["ney"][0], -16)
p2, q2 = offset(R["ney"][0], R["em"][0], -16)
a(f'<path d="M{p1[0]:.0f} {p1[1]:.0f} L{q1[0]:.0f} {q1[1]:.0f} L{q2[0]:.0f} {q2[1]:.0f}" fill="none" stroke="{ROUTE}" '
  f'stroke-width="3" stroke-dasharray="6 6" stroke-linejoin="round"/>')
a(f'<text x="628" y="330" font-size="11" font-weight="bold" fill="{ROUTE}">or another path,</text>')
a(f'<text x="628" y="344" font-size="11" font-weight="bold" fill="{ROUTE}">if a link is down</text>')

# clients
client(62, 120, "L&amp;SC Trusts*", LSC, R["lsc"][0])
client(110, 380, "Alder Hey", NW, R["nw"][0])
client(110, 440, "Liverpool Women's", NW, R["nw"][0])
client(110, 500, "MFT", NW, R["nw"][0])
client(LAB[0], LAB[1], "NW laboratory", NW, R["nw"][0])
client(450, 120, "Leeds laboratory", NEY, R["ney"][0])
client(800, 120, "Leeds Teaching Hospitals", NEY, R["ney"][0])
client(790, 500, "Nottingham Trust*", EM, R["em"][0])
client(230, 640, "EDMS", TRUST, R["trust"][0])
client(230, 705, "EPR", TRUST, R["trust"][0])
client(DERBY[0], DERBY[1], "Derby*", EM, R["em"][0])
client(900, 255, "Trusts*", OTHER, R["oth"][0])
client(900, 440, "Laboratory*", OTHER, R["oth"][0])

# routers on top
for key, ((x, y), colour, name) in R.items():
    a(f'<circle cx="{x}" cy="{y}" r="42" fill="#fff" stroke="{colour}" stroke-width="7"/>')
    a(f'<text x="{x}" y="{y + 2}" text-anchor="middle" font-size="18" font-weight="bold" fill="{INK}">RDX</text>')
    a(f'<text x="{x}" y="{y + 19}" text-anchor="middle" font-size="10" fill="{MUTED}">router</text>')
    if key == "ney":  # beside the router: the link to Nottingham runs below it
        a(f'<text x="{x + 52}" y="{y + 8}" font-size="13" font-weight="bold" fill="{colour}">{name}</text>')
    elif key == "lsc":  # under the router, left of the link to NW
        a(f'<text x="{x - 30}" y="{y + 62}" text-anchor="middle" font-size="13" font-weight="bold" fill="{colour}">{name}</text>')
    elif key == "nw":  # right of the link down to the Trust's RDX
        a(f'<text x="{x + 20}" y="{y + 62}" font-size="13" font-weight="bold" fill="{colour}">{name}</text>')
    else:
        a(f'<text x="{x}" y="{y + 62}" text-anchor="middle" font-size="13" font-weight="bold" fill="{colour}">{name}</text>')

# the route's label
a(f'<rect x="650" y="643" width="240" height="40" rx="6" fill="#fff" stroke="{ROUTE}" stroke-width="2"/>')
a(f'<text x="770" y="659" text-anchor="middle" font-size="12" font-weight="bold" fill="{INK}">A report for Derby: NW lab → NW RDX</text>')
a(f'<text x="770" y="675" text-anchor="middle" font-size="12" fill="{INK}">→ Nottingham RDX → Derby</text>')

a('</g>')
# key
kx, ky = 30, 745 + DY
a(f'<line x1="{kx}" y1="{ky}" x2="{kx+40}" y2="{ky}" stroke="{MESH}" stroke-width="10" stroke-linecap="round"/>')
a(f'<text x="{kx+50}" y="{ky+4}" font-size="11" fill="{INK}">link between RDXs</text>')
a(f'<line x1="{kx+170}" y1="{ky}" x2="{kx+210}" y2="{ky}" stroke="{FAINT}" stroke-width="2" stroke-dasharray="3 5"/>')
a(f'<text x="{kx+220}" y="{ky+4}" font-size="11" fill="{INK}">existing connection</text>')
a(f'<text x="{kx}" y="{ky+24}" font-size="11" font-style="italic" fill="{MUTED}">* illustrative</text>')
a('</svg>')


def write(svg_text, name="rdx_mesh"):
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
