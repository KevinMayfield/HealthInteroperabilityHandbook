"""Generate the handbook diagram images/document_from_wagons.svg (chapter 12): the reverse of the
order entry form (chapter 22). The wagons that arrive on the report train are assembled into a
document (a FHIR Composition, or CDA) for a shared care record or the Single Patient Record.

Sections follow the proposed Genomic Test Report layout (chapter 23, 4.4 Clinical documents).
"""

INK, MUTED = "#1d2b36", "#55636e"
WAGON, WAGON_FILL, FHIR, V2, DOC, DOC_LIGHT = "#7c2855", "#f3e9ee", "#0072ce", "#ed8b00", "#00a499", "#e6f6f5"
MONO = 'font-family="Menlo, Consolas, monospace"'

o = []
a = o.append
W, H = 960, 800
a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif">')
a('<title>Assembling the document from the wagons: the Patient, Encounter, PractitionerRole, ServiceRequest, Specimen, DiagnosticReport, Observation and PDF wagons that arrive on the report train fill the header and sections of a Composition, which leaves for the shared care record with its metadata</title>')
a(f'<rect width="{W}" height="{H}" fill="#fff"/>')
a(f'<text x="480" y="36" text-anchor="middle" font-size="22" font-weight="bold" fill="{INK}">Assembling the document from the wagons</text>')
a(f'<text x="480" y="60" text-anchor="middle" font-size="13" fill="{MUTED}">The reverse of the order form: the report train\'s wagons fill the header and sections of one document</text>')

# --- the wagons (left) ---------------------------------------------------------
WX, WW = 50, 290
wagons = [  # (name, v2, y)
    ("Patient", "PID"),
    ("Encounter", "PV1"),
    ("PractitionerRole", "OBR-32, ORC-12"),
    ("ServiceRequest", "ORC, OBR"),
    ("Specimen", "SPM"),
    ("DiagnosticReport", "OBR"),
    ("Observation", "OBX"),
    ("Report text", "OBX (FT, text/html)"),
    ("Report PDF", "OBX (ED), if sent"),
]
Y0, STEP = 150, 58
a(f'<text x="{WX + WW / 2}" y="{Y0 - 40}" text-anchor="middle" font-size="12" font-weight="bold" fill="{INK}">The wagons, from the report train</text>')
a(f'<text x="{WX + WW / 2}" y="{Y0 - 25}" text-anchor="middle" font-size="10.5" fill="{MUTED}">FHIR resource, and HL7 v2 segment (ORU_R01)</text>')
wy = {}
for i, (name, seg) in enumerate(wagons):
    cy = Y0 + i * STEP
    wy[name] = cy
    a(f'<rect x="{WX}" y="{cy - 20}" width="{WW}" height="40" rx="4" fill="{WAGON_FILL}" stroke="{WAGON}" stroke-width="2.5"/>')
    a(f'<text x="{WX + 14}" y="{cy + 5}" font-size="13" font-weight="bold" fill="{INK}">{name}</text>')
    a(f'<text x="{WX + WW - 12}" y="{cy + 5}" text-anchor="end" font-size="11" font-weight="bold" fill="{V2}" {MONO}>{seg}</text>')
    for cx in (WX + 26, WX + WW - 26):
        a(f'<circle cx="{cx}" cy="{cy + 21}" r="6" fill="{INK}"/>')

# --- the document (right) ------------------------------------------------------
DX, DW = 600, 310
DY = 92
doc_box = len(o)
a(None)  # placeholder: the document outline, sized once the parts are laid out
a(f'<rect x="{DX}" y="{DY}" width="{DW}" height="30" rx="8" fill="{DOC}"/>')
a(f'<rect x="{DX}" y="{DY + 20}" width="{DW}" height="10" fill="{DOC}"/>')
a(f'<text x="{DX + DW / 2}" y="{DY + 21}" text-anchor="middle" font-size="13" font-weight="bold" fill="#fff" letter-spacing="1.5">COMPOSITION · REPORT</text>')

parts = [  # (label, detail, y, kind)
    ("subject", "the patient", "header"),
    ("encounter", "the period of care", "header"),
    ("author, attester", "who reported, who signed it off", "header"),
    ("Referral", "why the test was done", "section"),
    ("Specimen", "what was tested", "section"),
    ("Result summary", "the headline result", "section"),
    ("Results", "the detail, as a table", "section"),
    ("Interpretation", "what it means", "section"),
    ("Presented form", "the PDF copy, if sent", "section"),
]
py = {}
y = DY + 58
a(f'<text x="{DX + 16}" y="{y - 10}" font-size="11" font-weight="bold" fill="{MUTED}">Header</text>')
for i, (label, detail, kind) in enumerate(parts):
    if kind == "section" and parts[i - 1][2] == "header":
        y += 20
        a(f'<text x="{DX + 16}" y="{y - 10}" font-size="11" font-weight="bold" fill="{MUTED}">Sections: narrative, plus optional entries</text>')
    fill = DOC_LIGHT if kind == "header" else "#f6fbfb"
    a(f'<rect x="{DX + 12}" y="{y}" width="{DW - 24}" height="46" rx="4" fill="{fill}" stroke="{DOC}" stroke-width="1.2"/>')
    font = MONO if kind == "header" else ""
    a(f'<text x="{DX + 24}" y="{y + 19}" font-size="12" font-weight="bold" fill="{INK}" {font}>{label}</text>')
    a(f'<text x="{DX + 24}" y="{y + 36}" font-size="10.5" fill="{MUTED}">{detail}</text>')
    py[label] = y + 23
    y += 56

o[doc_box] = f'<rect x="{DX}" y="{DY}" width="{DW}" height="{y - DY + 4}" rx="8" fill="#fff" stroke="{DOC}" stroke-width="3"/>'
links = [
    ("Patient", "subject"), ("Encounter", "encounter"), ("PractitionerRole", "author, attester"),
    ("ServiceRequest", "Referral"), ("Specimen", "Specimen"), ("DiagnosticReport", "Result summary"),
    ("Observation", "Results"), ("Observation", "Interpretation"), ("Report PDF", "Presented form"),
]
text_links = [("Report text", "Result summary"), ("Report text", "Results"), ("Report text", "Interpretation")]
for w, p in links + text_links:
    narrative = (w, p) in text_links
    colour, dash = (V2, ' stroke-dasharray="6 4"') if narrative else (DOC, "")
    x1, y1 = WX + WW + 6, wy[w]
    x2, y2 = DX + 4, py[p] + (6 if narrative else 0)
    a(f'<path d="M{x1} {y1} C {x1 + 110} {y1}, {x2 - 110} {y2}, {x2 - 10} {y2}" fill="none" stroke="{colour}" stroke-width="2"{dash}/>')
    a(f'<path d="M{x2 - 16} {y2 - 5} L{x2 - 6} {y2} L{x2 - 16} {y2 + 5}" fill="none" stroke="{colour}" stroke-width="2"/>')
# legend
LGY = Y0 + len(wagons) * STEP - 4
a(f'<line x1="{WX}" y1="{LGY}" x2="{WX + 30}" y2="{LGY}" stroke="{DOC}" stroke-width="2.5"/>')
a(f'<text x="{WX + 38}" y="{LGY + 4}" font-size="10.5" fill="{INK}">structured data: entries in the section</text>')
a(f'<line x1="{WX}" y1="{LGY + 18}" x2="{WX + 30}" y2="{LGY + 18}" stroke="{V2}" stroke-width="2.5" stroke-dasharray="6 4"/>')
a(f'<text x="{WX + 38}" y="{LGY + 22}" font-size="10.5" fill="{INK}">report text: narrative of the section</text>')
a(f'<text x="470" y="{Y0 - 40}" text-anchor="middle" font-size="11" font-weight="bold" fill="{DOC}">assemble</text>')
a(f'<text x="470" y="{Y0 - 26}" text-anchor="middle" font-size="10.5" fill="{MUTED}">at the depot gate</text>')

# --- metadata and the document train ---------------------------------------------
MY = 716
a(f'<rect x="50" y="{MY}" width="510" height="44" rx="8" fill="#eaf2fb" stroke="{FHIR}" stroke-width="2"/>')
a(f'<text x="66" y="{MY + 18}" font-size="12" font-weight="bold" fill="{INK}">Metadata on the outside, for the registry (NRL, XDS)</text>')
a(f'<text x="66" y="{MY + 35}" font-size="10.5" fill="{MUTED}">DocumentReference: patient, document type (LOINC), date, author</text>')
a(f'<rect x="600" y="{MY}" width="310" height="44" rx="7" fill="{DOC}"/>')
a(f'<rect x="884" y="{MY + 7}" width="18" height="14" rx="2" fill="#fff" opacity="0.8"/>')
a(f'<text x="742" y="{MY + 19}" text-anchor="middle" font-size="13" font-weight="bold" fill="#fff">Document train</text>')
a(f'<text x="742" y="{MY + 35}" text-anchor="middle" font-size="10" fill="#fff">XDS ITI-41 · MHD ITI-65 · HL7 v2 MDM_T02</text>')
a(f'<text x="480" y="{H - 14}" text-anchor="middle" font-size="12" font-weight="bold" fill="{DOC}">Report text fills the narrative of each section (option 2); option 3 adds the data wagons as structured entries.</text>')
a('</svg>')


def write(svg_text, name="document_from_wagons"):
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
