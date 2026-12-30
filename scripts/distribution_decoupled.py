"""Generate images/distribution_decoupled.svg for the Introduction (Organisations are distributed systems too):
between organisations, sharing is defined, but workflow often isn't.

The companion of distribution_trust_mesh.py, drawn the same way. Inside a Trust the integration engine is the hub.
Between organisations the nearest thing to a hub is the Health Information Exchange (HIE), a shared care record:
- IHE XDS (and XCA) based, such as One London, Lancashire and South Cumbria, and Cheshire and Merseyside; or
- next generation, IHE MHD and data APIs, such as the Yorkshire and Humber Care Record (YHCR) and SIDeR (Somerset).
Pathology and imaging networks are moving to this level too, running a shared LIMS, or a shared RIS and PACS,
for several Trusts. Its spokes (solid blue) define document and data sharing. Orders and reports between organisations are not defined
at this level (dashed, "?"). They can be defined in the same way as inside a Trust: NW Genomics added IHE LTW and
ILW (HL7 v2 OML_O21, ORU_R01, through the ROX) on top of the existing sharing (solid green).
Each organisation uses the colour of its level in the pyramid (distribution_pyramid.py)."""

INK, MUTED, LINK = "#1d2b36", "#55636e", "#8a96a0"
NAT, REG, ICS, L1 = "#7c2855", "#00a499", "#0072ce", "#425563"
WF = "#2e8b57"   # workflow defined on top: IHE LTW and ILW

o = []
a = o.append
W, H = 1000, 880
a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif">')
a('<title>Between organisations: a Health Information Exchange defines document and data sharing, but orders and '
  'reports are often not defined, except where, as NW Genomics did, IHE LTW and ILW are added</title>')
a(f'<rect width="{W}" height="{H}" fill="#fff"/>')
a(f'<text x="{W/2}" y="36" text-anchor="middle" font-size="22" font-weight="bold" fill="{INK}">'
  'Between organisations: sharing is defined, workflow often isn\u2019t</text>')
a(f'<text x="{W/2}" y="60" text-anchor="middle" font-size="13" fill="{MUTED}">'
  'A Health Information Exchange joins the organisations for documents and data; orders and reports are left to each pair</text>')


def text(x, y, t, size=12, colour=INK, weight="normal", anchor="middle"):
    a(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{colour}">{t}</text>')


def pill(x, y, lines, colour, w=170):
    h = 8 + 15 * len(lines)
    a(f'<rect x="{x-w/2}" y="{y-h/2}" width="{w}" height="{h}" rx="6" fill="#fff" stroke="{colour}" stroke-width="1.5"/>')
    for k, t in enumerate(lines):
        text(x, y - h / 2 + 16 + 15 * k, t, 11, colour, "bold")


def unknown(x, y):
    a(f'<circle cx="{x}" cy="{y}" r="12" fill="#fff" stroke="{LINK}" stroke-width="2"/>')
    text(x, y + 5, "?", 15, MUTED, "bold")


HUB = (500, 385)
ORGS = {  # key: centre x, centre y, title, colour, its own systems, sharing on its spoke
    "nhse": (500, 125, "NHS England", NAT, "NRL, PDM, NIR, GOMS", ("IHE XCA, NRL",)),
    "gp": (130, 165, "GP practice", L1, "GP clinical system", ("IHE XDS or MHD",)),
    "soc": (870, 165, "Community and social care", L1, "community and case records", ("IHE XDS or MHD",)),
    "path": (115, 385, "Pathology network", ICS, "shared LIMS", ("XDS or MHD",)),
    "img": (885, 385, "Imaging network", ICS, "shared RIS and PACS", ("XDS or MHD",)),
    "ta": (215, 615, "NHS Trust A", L1, "TIE, EPR, order comms", ("IHE XDS or MHD,", "data APIs")),
    "tb": (785, 615, "NHS Trust B", L1, "TIE, EPR, order comms", ("IHE XDS or MHD,", "data APIs")),
    "reg": (500, 775, "Region: genomics", REG, "ROX, Genomic LIMS", ("IHE XDS or MHD",)),
}
UNDEFINED = [("gp", "path"), ("ta", "path"), ("tb", "img"), ("ta", "tb")]  # orders and reports: often not defined
DEFINED = [("gp", "ta"), ("ta", "tb"), ("soc", "tb"), ("ta", "path"), ("tb", "img")]  # orders and reports
DEFINED = [("gp", "ta"), ("ta", "tb"), ("soc", "tb")]   # orders and reports: often not defined
DEFINED = [("reg", "ta"), ("reg", "tb")]                  # defined on top: IHE LTW and ILW, through the ROX

# sharing spokes, workflow links, then boxes on top
for k, (x, y, *_r) in ORGS.items():
    a(f'<line x1="{HUB[0]}" y1="{HUB[1]}" x2="{x}" y2="{y}" stroke="{ICS}" stroke-width="3"/>')
for p, q in UNDEFINED:
    (x0, y0), (x1, y1) = ORGS[p][:2], ORGS[q][:2]
    a(f'<line x1="{x0}" y1="{y0}" x2="{x1}" y2="{y1}" stroke="{LINK}" stroke-width="2" stroke-dasharray="6 5"/>')
for p, q in DEFINED:
    (x0, y0), (x1, y1) = ORGS[p][:2], ORGS[q][:2]
    a(f'<line x1="{x0}" y1="{y0}" x2="{x1}" y2="{y1}" stroke="{WF}" stroke-width="3"/>')

for k, (x, y, title, colour, systems, share) in ORGS.items():
    w, h = 210, 56
    a(f'<rect x="{x-w/2}" y="{y-h/2}" width="{w}" height="{h}" rx="10" fill="#fff" stroke="{colour}" stroke-width="2.5"/>')
    text(x, y - 4, title, 14, colour, "bold")
    text(x, y + 14, systems, 11.5, MUTED)
    f = {"nhse": 0.55, "reg": 0.7, "path": 0.57, "img": 0.57}.get(k, 0.5)
    pill(HUB[0] + (x - HUB[0]) * f, HUB[1] + (y - HUB[1]) * f, share, ICS, 100 if k in ("path", "img") else 120 if k == "reg" else 150)

for p, q in UNDEFINED:
    (x0, y0), (x1, y1) = ORGS[p][:2], ORGS[q][:2]
    if (p, q) == ("ta", "tb"):   # keep clear of the region's spoke, which crosses the middle
        unknown(410, y0)
        text(410, y0 + 30, "orders and reports?", 11.5, MUTED)
    else:
        unknown((x0 + x1) / 2, (y0 + y1) / 2)
for p, q in DEFINED:
    (x0, y0), (x1, y1) = ORGS[p][:2], ORGS[q][:2]
    pill((x0 + x1) / 2, (y0 + y1) / 2, ("IHE LTW and ILW", "OML_O21, ORU_R01"), WF, 140)

# the hub
a(f'<rect x="{HUB[0]-160}" y="{HUB[1]-52}" width="320" height="104" rx="12" fill="#eef4fb" stroke="{ICS}" stroke-width="3"/>')
text(HUB[0], HUB[1] - 24, "Health Information Exchange (HIE)", 15, ICS, "bold")
text(HUB[0], HUB[1] - 4, "shared care record, at ICS or regional level", 12, MUTED)
text(HUB[0], HUB[1] + 18, "IHE XDS: One London, L&amp;SC, C&amp;M", 11.5, INK)
text(HUB[0], HUB[1] + 36, "next generation, MHD and data APIs: YHCR, SIDeR", 11.5, INK)

# key
ky = 835
a(f'<line x1="40" y1="{ky}" x2="80" y2="{ky}" stroke="{ICS}" stroke-width="3"/>')
text(88, ky + 4, "sharing: defined by the HIE", 12, MUTED, anchor="start")
a(f'<line x1="300" y1="{ky}" x2="340" y2="{ky}" stroke="{LINK}" stroke-width="2" stroke-dasharray="6 5"/>')
a(f'<circle cx="358" cy="{ky}" r="10" fill="#fff" stroke="{LINK}" stroke-width="2"/>')
text(358, ky + 4, "?", 13, MUTED, "bold")
text(376, ky + 4, "orders and reports: often not defined", 12, MUTED, anchor="start")
a(f'<line x1="630" y1="{ky}" x2="670" y2="{ky}" stroke="{WF}" stroke-width="3"/>')
text(678, ky + 4, "workflow defined on top (NW Genomics)", 12, MUTED, anchor="start")
text(W / 2, ky + 30, "NW Genomics added IHE LTW and ILW, through the ROX, on top of the existing sharing: "
     "the same way the workflows are defined inside a Trust.", 11, MUTED)


def write(svg_text, name="distribution_decoupled"):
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
    a('</svg>')
    write("\n".join(o))
