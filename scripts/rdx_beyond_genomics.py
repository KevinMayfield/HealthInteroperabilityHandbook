"""Generate images/rdx_beyond_genomics.svg for the ROX introduction (Beyond genomics: pathology and imaging): one lane
per diagnostic service, showing who carries the order and report workflow and who delivers to the national record.

- Genomics: the ROX carries the workflow (IHE LTW and ILW: LAB-1, LAB-3) and delivers to the UGR.
- Pathology: NPEx carries the workflow; the ROX delivers the reports to the NHS England Single Patient Record.
- Imaging: the ROX carries the workflow (IHE Radiology Scheduled Workflow: RAD-2, RAD-128; RAD-4 and RAD-13 inside the
  imaging department) and delivers imaging reports (HL7 Europe Imaging Report) to the NHS England Single Patient
  Record; the images themselves are indexed and shared by the National Imaging Registry (NIR)."""

INK, MUTED = "#1d2b36", "#55636e"
GEN, PATH, IMG = "#0072ce", "#009639", "#7c2855"
ROX, NPEX, NAT = "#1d2b36", "#009639", "#00a499"
TINT = {"gen": "#eef4fb", "path": "#eef7f0", "img": "#f6eef3"}

o = []
a = o.append
W, H = 1000, 720
a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif">')
a('<title>Beyond genomics: the Regional Diagnostic Exchange for genomics, pathology and imaging</title>')
a('<defs>')
for name, colour in (("ink", INK), ("gen", GEN), ("path", PATH), ("img", IMG), ("nat", NAT)):
    a(f'<marker id="arr-{name}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
      f'<path d="M0 0 L10 5 L0 10 z" fill="{colour}"/></marker>')
a('</defs>')
a(f'<rect width="{W}" height="{H}" fill="#fff"/>')
a(f'<text x="{W/2}" y="36" text-anchor="middle" font-size="22" font-weight="bold" fill="{INK}">One exchange, three diagnostic services</text>')
a(f'<text x="{W/2}" y="60" text-anchor="middle" font-size="13" fill="{MUTED}">The ROX carries the order and report workflow where no network does, and delivers reports to the national record</text>')

C1, C2, C3 = 205, 515, 825      # column centres: requester, network, service
BW, BH = 200, 58                # box size


def box(cx, cy, title, sub, colour, fill="#fff", dash=None, bold=True):
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    a(f'<rect x="{cx-BW/2}" y="{cy-BH/2}" width="{BW}" height="{BH}" rx="10" fill="{fill}" stroke="{colour}" stroke-width="3"{ds}/>')
    a(f'<text x="{cx}" y="{cy-4}" text-anchor="middle" font-size="15" font-weight="{"bold" if bold else "normal"}" fill="{INK}">{title}</text>')
    a(f'<text x="{cx}" y="{cy+15}" text-anchor="middle" font-size="11" fill="{MUTED}">{sub}</text>')


def arrow(x1, y1, x2, y2, colour, marker, label="", lx=None, ly=None, anchor="middle", both=False):
    start = f' marker-start="url(#arr-{marker})"' if both else ""
    a(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{colour}" stroke-width="3" marker-end="url(#arr-{marker})"{start}/>')
    if label:
        lx = (x1 + x2) / 2 if lx is None else lx
        ly = (y1 + y2) / 2 - 8 if ly is None else ly
        a(f'<text x="{lx}" y="{ly}" text-anchor="{anchor}" font-size="11" fill="{INK}">{label}</text>')


def workflow(cy, colour, marker, order, report):
    """Order to the right above, report to the left below, between each pair of boxes on row 1."""
    for x1, x2 in ((C1 + BW / 2, C2 - BW / 2), (C2 + BW / 2, C3 - BW / 2)):
        arrow(x1 + 4, cy - 9, x2 - 4, cy - 9, colour, marker, order, ly=cy - 19)
        arrow(x2 - 4, cy + 9, x1 + 4, cy + 9, colour, marker, report, ly=cy + 29)


def lane(top, key, colour, name):
    a(f'<rect x="20" y="{top}" width="{W-40}" height="190" rx="14" fill="{TINT[key]}"/>')
    a(f'<rect x="20" y="{top}" width="34" height="190" rx="14" fill="{colour}"/>')
    a(f'<rect x="40" y="{top}" width="14" height="190" fill="{colour}"/>')
    a(f'<text transform="translate(42,{top+95}) rotate(-90)" text-anchor="middle" font-size="15" font-weight="bold" fill="#fff">{name}</text>')


# --- Genomics: the ROX carries the workflow and delivers to the UGR
top = 82
lane(top, "gen", GEN, "Genomics")
r1, r2 = top + 55, top + 140
box(C1, r1, "NHS Trust", "EPR (Order Placer)", GEN)
box(C2, r1, "ROX", "routes and converts", ROX, bold=True)
box(C3, r1, "Genomic laboratory", "GLH LIMS (Order Filler)", GEN)
workflow(r1, GEN, "gen", "order (LAB-1)", "report (LAB-3)")
box(C2, r2, "Unified Genomic Record", "NHS England Single Patient Record", NAT, fill="#fff")
arrow(C2, r1 + BH / 2 + 2, C2, r2 - BH / 2 - 4, NAT, "nat", "final reports", lx=C2 + 10, ly=(r1 + r2) / 2 + 4, anchor="start")
a(f'<text x="{C3}" y="{r2+4}" text-anchor="middle" font-size="12" fill="{MUTED}">IHE LTW and ILW; sub-orders</text>')
a(f'<text x="{C3}" y="{r2+20}" text-anchor="middle" font-size="12" fill="{MUTED}">between laboratories (LAB-35, LAB-36)</text>')

# --- Pathology: NPEx carries the workflow; the ROX delivers to the Single Patient Record
top = 290
lane(top, "path", PATH, "Pathology")
r1, r2 = top + 55, top + 140
box(C1, r1, "NHS Trust", "EPR (Order Placer)", PATH)
box(C2, r1, "NPEx", "the pathology network", NPEX)
box(C3, r1, "Pathology laboratory", "LIMS (Order Filler)", PATH)
workflow(r1, PATH, "path", "order", "report")
box(C3, r2, "ROX", "delivery to the national record", ROX)
box(C2, r2, "Single Patient Record", "NHS England (pathology reports)", NAT)
arrow(C3, r1 + BH / 2 + 2, C3, r2 - BH / 2 - 4, PATH, "path", "reports", lx=C3 + 10, ly=(r1 + r2) / 2 + 4, anchor="start")
arrow(C3 - BW / 2 - 2, r2, C2 + BW / 2 + 4, r2, NAT, "nat", "in the form", ly=r2 - 10)
a(f'<text x="{(C2+C3)/2}" y="{r2+20}" text-anchor="middle" font-size="11" fill="{INK}">it asks for</text>')

# --- Imaging: the ROX carries the workflow (IHE Radiology Scheduled Workflow) and delivers the reports to the Single
#     Patient Record; the NIR indexes and shares the images
top = 498
lane(top, "img", IMG, "Imaging")
r1, r2 = top + 55, top + 140
box(C1, r1, "NHS Trust", "EPR (Order Placer)", IMG)
box(C2, r1, "ROX", "routes and converts", ROX)
box(C3, r1, "Imaging department", "RIS (Order Filler), PACS", IMG)
workflow(r1, IMG, "img", "order (RAD-2)", "report (RAD-128)")
box(C2, r2, "Single Patient Record", "NHS England (imaging reports)", NAT)
arrow(C2, r1 + BH / 2 + 2, C2, r2 - BH / 2 - 4, NAT, "nat", "reports (EU Imaging Report)", lx=C2 + 10, ly=(r1 + r2) / 2 + 4, anchor="start")
box(C3, r2, "National Imaging Registry", "indexes and shares the images", NAT)
arrow(C3, r1 + BH / 2 + 2, C3, r2 - BH / 2 - 4, NAT, "nat", "images", lx=C3 + 10, ly=(r1 + r2) / 2 + 4, anchor="start")
a(f'<text x="{C1}" y="{r2-4}" text-anchor="middle" font-size="12" fill="{MUTED}">IHE Radiology Scheduled Workflow;</text>')
a(f'<text x="{C1}" y="{r2+12}" text-anchor="middle" font-size="12" fill="{MUTED}">inside the department, RIS to</text>')
a(f'<text x="{C1}" y="{r2+28}" text-anchor="middle" font-size="12" fill="{MUTED}">PACS: RAD-4, RAD-13</text>')

a(f'<text x="{W/2}" y="{H-12}" text-anchor="middle" font-size="11" font-style="italic" fill="{MUTED}">Illustrative. Genomic orders and reports are live today, the UGR is planned; pathology and imaging reports to the Single Patient Record, and the imaging workflow, are possible extensions.</text>')
a('</svg>')


def write(svg_text, name="rdx_beyond_genomics"):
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
