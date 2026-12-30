"""Generate the handbook diagram images/clearing_house_wagons.svg (chapter 21): copies of the wagons
reach the clearing house and are flattened into analytic tables, OMOP CDM and the NHS FDP
Canonical Data Model, with the labels that don't survive the journey marked.

Mappings follow FDPCanonicalDataModel.md (FDP as an analytic model; identifiers and codes).
"""

INK, MUTED = "#1d2b36", "#55636e"
WAGON, WAGON_FILL, V2, ANA, MISSING = "#7c2855", "#f3e9ee", "#ed8b00", "#5a4fcf", "#c8102e"
MONO = 'font-family="Menlo, Consolas, monospace"'

o = []
a = o.append
W, H = 960, 740
a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif">')
a('<title>The wagons at the clearing house: copies of the Patient, Encounter, ServiceRequest, Specimen, DiagnosticReport and Observation wagons are flattened into OMOP CDM tables and NHS FDP Canonical Data Model objects; orders, spell numbers, order numbers and LOINC codes do not all survive</title>')
a(f'<rect width="{W}" height="{H}" fill="#fff"/>')
a(f'<text x="480" y="36" text-anchor="middle" font-size="22" font-weight="bold" fill="{INK}">The wagons at the clearing house</text>')
a(f'<text x="480" y="60" text-anchor="middle" font-size="13" fill="{MUTED}">Copies of the wagons are flattened into analytic tables; not every label survives the journey</text>')

rows = [  # wagon, v2, omop (text, missing?), fdp (text, missing?)
    ("Patient", "PID", ("person", False), ("Patient (+ identifier history)", False)),
    ("Encounter", "PV1", ("visit_occurrence, visit_detail", False), ("Admission, Outpatient Activity: no spell identifier", "partial")),
    ("ServiceRequest", "ORC, OBR", ("no order table", True), ("no order object: Order Status on Test Result, no order numbers", "partial")),
    ("Specimen", "SPM", ("specimen", False), ("Laboratory Number on Test Result only", "partial")),
    ("DiagnosticReport", "OBR", ("measurement, note", False), ("Test Result, or a document", False)),
    ("Observation", "OBX", ("measurement, observation", False), ("Test Result, Observation: no LOINC", "partial")),
]
WX, WW = 40, 250
OX, OW = 360, 250
FX, FW = 640, 290
Y0, STEP = 176, 76
a(f'<text x="{WX + WW / 2}" y="{Y0 - 60}" text-anchor="middle" font-size="12" font-weight="bold" fill="{INK}">The wagons (copies)</text>')
a(f'<text x="{WX + WW / 2}" y="{Y0 - 44}" text-anchor="middle" font-size="10.5" fill="{MUTED}">FHIR resource, and HL7 v2 segment</text>')
a(f'<text x="{OX + OW / 2}" y="{Y0 - 60}" text-anchor="middle" font-size="12" font-weight="bold" fill="{ANA}">OMOP CDM (research)</text>')
a(f'<text x="{OX + OW / 2}" y="{Y0 - 44}" text-anchor="middle" font-size="10.5" fill="{MUTED}">tables, with standard concepts</text>')
a(f'<text x="{FX + FW / 2}" y="{Y0 - 60}" text-anchor="middle" font-size="12" font-weight="bold" fill="{ANA}">NHS FDP Canonical Data Model</text>')
a(f'<text x="{FX + FW / 2}" y="{Y0 - 44}" text-anchor="middle" font-size="10.5" fill="{MUTED}">objects, with national and local codes</text>')


def wrap(text, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > width:
            lines.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    lines.append(cur)
    return lines


def table_box(x, w, cy, text, state):
    if state is True:
        a(f'<rect x="{x}" y="{cy - 24}" width="{w}" height="48" rx="4" fill="#fff" stroke="{MISSING}" stroke-width="2" stroke-dasharray="5 4"/>')
        colour = MISSING
    else:
        a(f'<rect x="{x}" y="{cy - 24}" width="{w}" height="48" rx="4" fill="#f1effc" stroke="{ANA}" stroke-width="1.8"/>')
        # a little table-grid icon
        for k in range(3):
            a(f'<line x1="{x + 10}" y1="{cy - 12 + k * 10}" x2="{x + 30}" y2="{cy - 12 + k * 10}" stroke="{ANA}" stroke-width="1.5"/>')
        a(f'<line x1="{x + 20}" y1="{cy - 14}" x2="{x + 20}" y2="{cy + 10}" stroke="{ANA}" stroke-width="1.5"/>')
        colour = INK
    tx = x + (14 if state is True else 40)
    lines = wrap(text, (w - (28 if state is True else 52)) // 6.3)
    first_y = cy + 4 - 7 * (len(lines) - 1)
    for i, line in enumerate(lines):
        a(f'<text x="{tx}" y="{first_y + i * 14}" font-size="11" fill="{colour}">{line}</text>')
    if state == "partial":
        a(f'<circle cx="{x + w - 10}" cy="{cy - 14}" r="6" fill="{MISSING}"/>')
        a(f'<text x="{x + w - 10}" y="{cy - 10}" text-anchor="middle" font-size="9" font-weight="bold" fill="#fff">!</text>')


for i, (name, seg, omop, fdp) in enumerate(rows):
    cy = Y0 + i * STEP
    a(f'<rect x="{WX}" y="{cy - 20}" width="{WW}" height="40" rx="4" fill="{WAGON_FILL}" stroke="{WAGON}" stroke-width="2.5"/>')
    a(f'<text x="{WX + 14}" y="{cy + 5}" font-size="13" font-weight="bold" fill="{INK}">{name}</text>')
    a(f'<text x="{WX + WW - 12}" y="{cy + 5}" text-anchor="end" font-size="11" font-weight="bold" fill="{V2}" {MONO}>{seg}</text>')
    for cx in (WX + 26, WX + WW - 26):
        a(f'<circle cx="{cx}" cy="{cy + 21}" r="6" fill="{INK}"/>')
    a(f'<line x1="{WX + WW + 6}" y1="{cy}" x2="{OX - 10}" y2="{cy}" stroke="{ANA}" stroke-width="2" stroke-dasharray="2 3"/>')
    a(f'<path d="M{OX - 16} {cy - 5} L{OX - 6} {cy} L{OX - 16} {cy + 5}" fill="none" stroke="{ANA}" stroke-width="2"/>')
    table_box(OX, OW, cy, omop[0], omop[1])
    table_box(FX, FW, cy, fdp[0], fdp[1])

a(f'<text x="{(WX + WW + OX) / 2}" y="{Y0 - 60}" text-anchor="middle" font-size="11" font-weight="bold" fill="{ANA}">ETL</text>')
a(f'<text x="{(WX + WW + OX) / 2}" y="{Y0 - 44}" text-anchor="middle" font-size="10.5" fill="{MUTED}">overnight</text>')

# legend and lessons
LY = Y0 + len(rows) * STEP - 10
a(f'<circle cx="{WX + 8}" cy="{LY}" r="6" fill="{MISSING}"/><text x="{WX + 8}" y="{LY + 4}" text-anchor="middle" font-size="9" font-weight="bold" fill="#fff">!</text>')
a(f'<text x="{WX + 22}" y="{LY + 4}" font-size="11" fill="{INK}">a label that does not fully survive</text>')
a(f'<rect x="{WX + 260}" y="{LY - 9}" width="28" height="18" rx="3" fill="#fff" stroke="{MISSING}" stroke-width="2" stroke-dasharray="5 4"/>')
a(f'<text x="{WX + 296}" y="{LY + 4}" font-size="11" fill="{INK}">no table for the wagon</text>')

BY = LY + 26
a(f'<rect x="40" y="{BY}" width="880" height="76" rx="8" fill="{WAGON_FILL}" stroke="{WAGON}" stroke-width="2"/>')
a(f'<text x="480" y="{BY + 24}" text-anchor="middle" font-size="13" font-weight="bold" fill="{WAGON}">Flattening loses the labels that join the record back together</text>')
a(f'<text x="480" y="{BY + 44}" text-anchor="middle" font-size="11.5" fill="{INK}">The spell number and the order numbers are what join a result to its order and its period of care. If they are not in the</text>')
a(f'<text x="480" y="{BY + 61}" text-anchor="middle" font-size="11.5" fill="{INK}">analytic model, they can\'t be used downstream: fix the contract upstream, and carry the identifiers through.</text>')
a('</svg>')


def write(svg_text, name="clearing_house_wagons"):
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
