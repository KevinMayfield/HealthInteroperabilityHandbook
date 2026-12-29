"""Generate images/rdx_node.svg for the RDX introduction (A genomic NPEx, built as a mesh): one RDX node in detail,
in the style of rdx_mesh.py. On the left, the systems in its area (LIMS, EPR, EDMS) reach it through their local TIE,
which translates local HL7 v2 or FHIR to the RDX's canonical model; the link from the TIE to the RDX uses one of four
standards. On the right, the RDX talks to neighbouring RDXs with FHIR Messaging, and shares who it can reach with a
gossip protocol. Nottingham is illustrative."""

INK, MUTED, FAINT = "#1d2b36", "#55636e", "#8a8f94"
NW, NEY, EM = "#0072ce", "#009639", "#7c2855"
MESH, ROUTE, NATIONAL, GOSSIP = "#b8bec4", "#ed8b00", "#1d2b36", "#00a499"
CLIENT_FILL = "#f4f6f8"

o = []
a = o.append
W, H = 960, 600
a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif">')
a('<title>Inside an RDX node: local systems connect through their TIE using one of four standards; RDXs exchange FHIR messages and share who they can reach by gossip</title>')
a(f'<rect width="{W}" height="{H}" fill="#fff"/>')
a(f'<text x="{W/2}" y="36" text-anchor="middle" font-size="22" font-weight="bold" fill="{INK}">Inside an RDX node</text>')
a(f'<text x="{W/2}" y="60" text-anchor="middle" font-size="13" fill="{MUTED}">Local systems connect through their TIE; RDXs send each other FHIR messages, and share who they can reach by gossip</text>')


def line(p, q, colour, w=6, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    a(f'<line x1="{p[0]}" y1="{p[1]}" x2="{q[0]}" y2="{q[1]}" stroke="{colour}" stroke-width="{w}" stroke-linecap="round"{d}/>')


def text(x, y, s, size=12, colour=INK, weight="normal", anchor="middle", style="normal"):
    a(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" font-style="{style}" fill="{colour}">{s}</text>')


def client(x, y, label, colour, sub=None):
    tw = 120
    a(f'<rect x="{x - tw/2}" y="{y - 22}" width="{tw}" height="44" rx="6" fill="{CLIENT_FILL}" stroke="{colour}" stroke-width="1.5"/>')
    text(x, y - 3 if sub else y + 4, label, 13, INK, "bold")
    if sub:
        text(x, y + 13, sub, 10, MUTED)


def router(x, y, r, colour, name, sub=None):
    a(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff" stroke="{colour}" stroke-width="7"/>')
    text(x, y + 2, "RDX", 18, INK, "bold")
    text(x, y + 19, "router", 10, MUTED)
    text(x, y + r + 20, name, 13, colour, "bold")


C = (600, 330)  # this RDX
RC = 96
N1, N2 = (860, 200), (860, 470)  # neighbouring RDXs
TIE = (200, 170, 112, 320)  # x, y, w, h

# national services, above: the node may be a gateway
a(f'<rect x="{C[0]-150}" y="84" width="300" height="50" rx="10" fill="#fff" stroke="{NATIONAL}" stroke-width="2"/>')
text(C[0], 106, "National services and pathology networks", 13, INK, "bold")
text(C[0], 123, "GOMS, Genomics England, UGR, NPEx", 11, MUTED)
line((C[0], 134), (C[0], C[1] - RC), NATIONAL, 4, "10 6")
text(C[0] + 8, 170, "gateway (some RDXs)", 11, INK, "bold", "start")

# links to the neighbouring RDXs: the mesh link, the FHIR messages on it, and the gossip beside it
import math
for n in (N1, N2):
    line(C, n, MESH, 14)
    dx, dy = n[0] - C[0], n[1] - C[1]
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    ox, oy = -uy * 14, ux * 14  # offset for the gossip line
    p = (C[0] + ux * RC, C[1] + uy * RC)
    q = (n[0] - ux * 52, n[1] - uy * 52)
    line(p, q, ROUTE, 5)
    side = -1 if n is N1 else 1
    line((p[0] - ox * side, p[1] - oy * side), (q[0] - ox * side, q[1] - oy * side), GOSSIP, 3, "6 5")
router(*N1, 48, NEY, "Leeds GLH RDX")
router(*N2, 48, EM, "Nottingham RDX*")
# labels for the two protocols, between the routers
text(800, 300, "FHIR Messaging", 12, ROUTE, "bold")
text(800, 315, "orders, reports, status", 11, MUTED)
text(800, 362, "Gossip", 12, GOSSIP, "bold")
text(800, 377, "who each RDX can reach", 11, MUTED)

# the local TIE
tx, ty, tw, th = TIE
a(f'<rect x="{tx}" y="{ty}" width="{tw}" height="{th}" rx="12" fill="#fff" stroke="{FAINT}" stroke-width="2.5"/>')
text(tx + tw/2, ty + 28, "Local TIE", 15, INK, "bold")
for i, s in enumerate(["translates the", "system's own", "HL7 v2 or FHIR", "to the RDX's", "canonical model"]):
    text(tx + tw/2, ty + th/2 - 30 + i * 16, s, 11, MUTED)
text(tx + tw/2, ty + th - 16, "(where needed)", 10, MUTED, style="italic")

# local systems into the TIE
for y, name, sub in [(220, "LIMS", "laboratory"), (330, "EPR", "patient record"), (440, "EDMS", "documents")]:
    line((150, y), (tx, y), NW, 2, "3 5")
    client(90, y, name, NW, sub)
text(90, 498, "local formats", 11, MUTED, style="italic")

# the TIE to the RDX: one of four standards
stds = [("FHIR Messaging", "FHIR LTW / ILW"), ("HL7 v2 messaging", "IHE LTW / ILW"),
        ("IHE MHD", "documents, FHIR JSON"), ("IHE XDS", "documents, XML")]
for i, (name, sub) in enumerate(stds):
    y = 220 + i * 75
    end_y = C[1] + (y - C[1]) * 0.55
    ex = C[0] - math.sqrt(max(RC**2 - (end_y - C[1])**2, 0))
    line((tx + tw, y), (ex, end_y), NW, 3)
    # a label on the line, centred where the line crosses mx
    mx = 412
    my = y + (end_y - y) * (mx - tx - tw) / (ex - tx - tw)
    a(f'<rect x="{mx - 70}" y="{my - 19}" width="140" height="38" rx="19" fill="#fff" stroke="{NW}" stroke-width="2"/>')
    text(mx, my - 3, name, 12, INK, "bold")
    text(mx, my + 12, sub, 10, MUTED)
text(412, 520, "one of four standards", 11, MUTED, style="italic")

# this RDX, on top
a(f'<circle cx="{C[0]}" cy="{C[1]}" r="{RC}" fill="#fff" stroke="{NW}" stroke-width="9"/>')
text(C[0], C[1] - 32, "RDX", 24, INK, "bold")
text(C[0], C[1] - 8, "canonical model", 12, INK)
text(C[0], C[1] + 10, "routing", 12, INK)
text(C[0], C[1] + 28, "directory: who can", 12, INK)
text(C[0], C[1] + 44, "be reached, and how", 12, INK)
text(C[0], C[1] + RC + 26, "NW Genomics RDX", 14, NW, "bold")

# key
kx, ky = 30, 568
line((kx, ky), (kx + 40, ky), MESH, 12)
text(kx + 50, ky + 4, "link between RDXs", 11, INK, anchor="start")
line((kx + 180, ky), (kx + 220, ky), ROUTE, 5)
text(kx + 230, ky + 4, "FHIR messages", 11, INK, anchor="start")
line((kx + 340, ky), (kx + 380, ky), GOSSIP, 3, "6 5")
text(kx + 390, ky + 4, "gossip", 11, INK, anchor="start")
line((kx + 460, ky), (kx + 500, ky), NW, 2, "3 5")
text(kx + 510, ky + 4, "existing local connection", 11, INK, anchor="start")
text(W - 30, ky + 4, "* illustrative", 11, MUTED, anchor="end", style="italic")
a('</svg>')


def write(svg_text, name="rdx_node"):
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
