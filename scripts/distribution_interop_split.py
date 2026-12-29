"""Generate images/distribution_interop_split.svg for the Introduction (Types of interoperability): how
interoperability splits within an NHS Trust, an ICS, a region and nationally.

- Left, operational: the workflows (orders, reports) and data and document sharing for direct care, supported by
  software engineering (HL7 v2, FHIR, IHE). EHR standards sit inside each application.
- Right, analytical: copies of the same data for reporting, population health, registries and research,
  supported by data engineering (pipelines, datasets, OMOP).
- Each row uses the colour of its level in the pyramid (distribution_pyramid.py); the arrows are the copies taken
  from the operational side, after the event."""

INK, MUTED, LINK = "#1d2b36", "#55636e", "#8a96a0"
SWE, DE = "#2f6db5", "#2e8b57"
ROWS = [  # top to bottom: level, colour, operational systems, analytical systems
    ("National", "#7c2855",
     "e-RS, EPS, GOMS, NRL and PDM, care directories",
     "NDRS registries (COSD), SUS, the Federated Data Platform"),
    ("Region", "#00a499",
     "Genomics: RIE, Genomic LIMS, operational data platform",
     "Secure Data Environments for research, regional reporting"),
    ("ICS", "#0072ce",
     "Shared care record (IHE XDS); pathology and imaging networks (shared LIMS, RIS, PACS)",
     "Population health management, ICS data platform, FDP"),
    ("NHS Trust", "#425563",
     "EPR and PAS, order comms, LIMS, RIS, PACS, EDMS, EPMA, joined by the TIE",
     "Trust data warehouse and reporting; national dataset submissions"),
]

o = []
a = o.append
W, H = 1000, 675
a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif">')
a('<title>Types of interoperability: operational workflows supported by software engineering, and analytics '
  'supported by data engineering, at each level from NHS Trust to national</title>')
a(f'<rect width="{W}" height="{H}" fill="#fff"/>')
a(f'<text x="{W/2}" y="36" text-anchor="middle" font-size="22" font-weight="bold" fill="{INK}">'
  'Operational and analytical, at every level</text>')
a(f'<text x="{W/2}" y="60" text-anchor="middle" font-size="13" fill="{MUTED}">'
  'Workflows and sharing for direct care are software engineering; copies for analytics are data engineering</text>')


def text(x, y, t, size=12, colour=INK, weight="normal", anchor="middle"):
    a(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{colour}">{t}</text>')


def wrap(t, n):
    words, lines, cur = t.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > n:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    return lines + [cur]


LX, LW = 150, 400   # operational column
RX, RW = 650, 330   # analytical column
TOP, RH, GAP = 160, 90, 16

# column headers
a(f'<rect x="{LX}" y="84" width="{LW}" height="56" rx="10" fill="#eef4fb" stroke="{SWE}" stroke-width="2.5"/>')
text(LX + LW / 2, 106, "Operational: software engineering", 15, SWE, "bold")
text(LX + LW / 2, 126, "workflow (orders, reports), data and document sharing", 12, MUTED)
a(f'<rect x="{RX}" y="84" width="{RW}" height="56" rx="10" fill="#eef7f1" stroke="{DE}" stroke-width="2.5"/>')
text(RX + RW / 2, 106, "Analytical: data engineering", 15, DE, "bold")
text(RX + RW / 2, 126, "copies for reporting, registries, research", 12, MUTED)

for i, (level, colour, ops, an) in enumerate(ROWS):
    y = TOP + i * (RH + GAP)
    mid = y + RH / 2
    text(20, mid + 5, level, 15, colour, "bold", "start")
    for x, w, body in ((LX, LW, ops), (RX, RW, an)):
        a(f'<rect x="{x}" y="{y}" width="{w}" height="{RH}" rx="10" fill="#fff" stroke="{colour}" stroke-width="2.5"/>')
        lines = wrap(body, 50 if w == LW else 40)
        for k, line in enumerate(lines):
            text(x + w / 2, mid - 8 * (len(lines) - 1) + 16 * k + 4, line, 12.5, INK)
    # the copies, after the event
    a(f'<line x1="{LX + LW + 8}" y1="{mid}" x2="{RX - 12}" y2="{mid}" stroke="{LINK}" stroke-width="2.5"/>')
    a(f'<polygon points="{RX - 4},{mid} {RX - 14},{mid - 6} {RX - 14},{mid + 6}" fill="{LINK}"/>')
    text((LX + LW + RX) / 2, mid - 8, "copies", 11, MUTED)

# how each side is joined
yb = TOP + 4 * (RH + GAP) + 4
text(LX + LW / 2, yb + 8, "HL7 v2, FHIR Messaging and REST APIs, IHE LTW, XDS and XCA", 12, SWE, "bold")
text(LX + LW / 2, yb + 26, "as care happens", 11.5, MUTED)
text(RX + RW / 2, yb + 8, "pipelines, national datasets, OMOP", 12, DE, "bold")
text(RX + RW / 2, yb + 26, "after the event", 11.5, MUTED)
a(f'<rect x="{LX}" y="{yb + 40}" width="{LW}" height="34" rx="8" fill="#fff" stroke="{LINK}" stroke-width="1.5" '
  f'stroke-dasharray="5 4"/>')
text(LX + LW / 2, yb + 62, "EHR standards sit inside each application: templates and forms", 12, MUTED)


def write(svg_text, name="distribution_interop_split"):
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
