"""Generate images/distribution_trust_mesh.svg for the Introduction (Organisations are distributed systems too):
inside an NHS Trust the workflows are defined.

The companion of distribution_decoupled.py. Between organisations the exchanges are often not defined (dashed, "?").
Inside a Trust, the Trust integration engine (TIE) joins the systems, and the Trust's integration team defines each
exchange, mostly as HL7 v2 messages (solid, labelled). The TIE is also the Trust's way out to other organisations,
where the exchange is again often not defined.

Messages, by spoke (what the system sends; what it receives):
- EPR and PAS: ADT (A01 admit, A03 discharge, A08 update) to every system; results and documents back.
- Order comms: orders, OML_O21 (pathology, IHE LTW) and OMG_O19 (radiology, IHE RAD-2); results ORU_R01 back.
- LIMS: ADT and OML_O21 in; ORU_R01 out.  RIS: ADT and OMG_O19 in; ORU_R01 report out.
- PACS: OMI_O23 procedure scheduled (IHE RAD-4) from the RIS; DICOM to and from the modalities.
  Radiology orders and scheduling in older HL7 v2 (2.3) are ORM_O01, still common.
- EDMS: MDM_T02, letters and reports as documents.  EPMA and pharmacy: RDE_O11 pharmacy order, RDS_O13 dispense;
  less common, as EPMA and pharmacy are often from one supplier.
- Specialist systems (ED, maternity, cancer): ADT in; orders, results and documents."""

INK, MUTED, LINK = "#1d2b36", "#55636e", "#8a96a0"
L1, V2 = "#425563", "#2f6db5"

o = []
a = o.append
W, H = 1000, 756
a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif">')
a('<title>Inside an NHS Trust the workflows are defined: the Trust integration engine joins the systems with '
  'HL7 v2 messages; the exchange with other organisations is often not defined</title>')
a(f'<rect width="{W}" height="{H}" fill="#fff"/>')
a(f'<text x="{W/2}" y="36" text-anchor="middle" font-size="22" font-weight="bold" fill="{INK}">'
  'Inside an NHS Trust: the workflows are defined</text>')
a(f'<text x="{W/2}" y="60" text-anchor="middle" font-size="13" fill="{MUTED}">'
  'The Trust integration engine joins its systems with HL7 v2 messages the Trust defines; '
  'beyond the Trust, the exchange is often not defined</text>')


def text(x, y, t, size=12, colour=INK, weight="normal", anchor="middle"):
    a(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{colour}">{t}</text>')


HUB = (500, 375)
SYSTEMS = [  # centre x, centre y, title, sub, messages on its spoke (two lines)
    (500, 125, "EPR and PAS", "patients, encounters, notes", ("ADT A01, A03, A08 out", "ORU_R01, MDM_T02 in")),
    (215, 170, "Order comms", "often part of the EPR", ("OML_O21, OMG_O19 out", "(older: ORM_O01)", "ORU_R01 in")),
    (115, 340, "LIMS", "pathology", ("ADT, OML_O21 in", "ORU_R01 out")),
    (135, 520, "RIS", "radiology", ("ADT, OMG_O19 in", "(older: ORM_O01)", "ORU_R01 out")),
    (320, 640, "PACS", "images; DICOM to modalities", ("OMI_O23 in (IHE RAD-4)", "(older: ORM_O01)")),
    (680, 640, "EDMS", "letters and reports", ("MDM_T02 in", "documents (PDF)")),
    (865, 520, "Pharmacy", "dispensing and stock", ("RDE_O11 in", "RDS_O13 out*")),
    (885, 340, "EPMA", "prescribing, administration", ("ADT in", "RDE_O11 out*")),
    (785, 170, "Specialist systems", "ED, maternity, cancer", ("ADT in; orders,", "results, MDM")),
]

# spokes first, so the boxes and labels sit on top
for x, y, *_ in SYSTEMS:
    a(f'<line x1="{HUB[0]}" y1="{HUB[1]}" x2="{x}" y2="{y}" stroke="{V2}" stroke-width="3"/>')
# the way out to other organisations: often not defined
OUT = (500, 560)
a(f'<line x1="{HUB[0]}" y1="{HUB[1]}" x2="{OUT[0]}" y2="{OUT[1]}" stroke="{LINK}" stroke-width="2" stroke-dasharray="6 5"/>')

for x, y, title, sub, msgs in SYSTEMS:
    w, h = 190, 58
    a(f'<rect x="{x-w/2}" y="{y-h/2}" width="{w}" height="{h}" rx="10" fill="#fff" stroke="{L1}" stroke-width="2.5"/>')
    text(x, y - 4, title, 14, L1, "bold")
    text(x, y + 14, sub, 11.5, MUTED)
    # the messages, on the spoke, nearer the hub than the system
    f = 0.66 if title == "EPR and PAS" else 0.52  # the top spoke is short: keep its label clear of its neighbours
    mx, my = HUB[0] + (x - HUB[0]) * f, HUB[1] + (y - HUB[1]) * f
    pw, ph = 160, 8 + 15 * len(msgs)
    a(f'<rect x="{mx-pw/2}" y="{my-ph/2}" width="{pw}" height="{ph}" rx="6" fill="#ffffff" stroke="{V2}" stroke-width="1.5"/>')
    for k, m in enumerate(msgs):
        older = m.startswith("(older")
        text(mx, my - ph / 2 + 16 + 15 * k, m, 10.5 if older else 11, MUTED if older else V2, "normal" if older else "bold")

# the hub
a(f'<rect x="{HUB[0]-115}" y="{HUB[1]-38}" width="230" height="76" rx="12" fill="#eef4fb" stroke="{V2}" stroke-width="3"/>')
text(HUB[0], HUB[1] - 6, "Trust integration engine", 15, V2, "bold")
text(HUB[0], HUB[1] + 14, "(TIE): routes, translates, audits", 12, MUTED)

# other organisations, beyond the Trust
a(f'<rect x="{OUT[0]-95}" y="{OUT[1]-2}" width="190" height="46" rx="10" fill="#fff" stroke="{LINK}" '
  f'stroke-width="2" stroke-dasharray="6 5"/>')
text(OUT[0], OUT[1] + 18, "Other organisations", 13, MUTED, "bold")
text(OUT[0], OUT[1] + 34, "GP, ICS, region, national", 11, MUTED)
cy = (HUB[1] + 38 + OUT[1]) / 2
a(f'<circle cx="{OUT[0]}" cy="{cy}" r="12" fill="#fff" stroke="{LINK}" stroke-width="2"/>')
text(OUT[0], cy + 5, "?", 15, MUTED, "bold")

text(W / 2, 728, "Radiology: OMG_O19 and OMI_O23 are HL7 v2.5.1 (IHE RAD); many Trusts still use the older ORM_O01.", 11, MUTED)
text(W / 2, 744, "* Pharmacy messages are less common: EPMA and pharmacy are often from one supplier, and don't exchange HL7 between them.", 11, MUTED)
# key
a(f'<line x1="120" y1="698" x2="160" y2="698" stroke="{V2}" stroke-width="3"/>')
text(170, 702, "inside the Trust: defined by its integration team, mostly HL7 v2", 12, MUTED, anchor="start")
a(f'<line x1="560" y1="698" x2="600" y2="698" stroke="{LINK}" stroke-width="2" stroke-dasharray="6 5"/>')
a(f'<circle cx="620" cy="698" r="10" fill="#fff" stroke="{LINK}" stroke-width="2"/>')
text(620, 702, "?", 13, MUTED, "bold")
text(640, 702, "beyond the Trust: often not defined", 12, MUTED, anchor="start")


def write(svg_text, name="distribution_trust_mesh"):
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
