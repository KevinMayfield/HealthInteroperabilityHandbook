"""Generate the handbook diagram images/composition_wagon.svg: breakdown of the Composition (HTML + PDF) wagon (Genomic Test Report)."""

INK, MUTED = "#1d2b36", "#55636e"
DOC, DOC_LIGHT = "#00a499", "#e6f6f5"
V2, FHIR = "#ed8b00", "#0072ce"
MONO = 'font-family="Menlo, Consolas, monospace"'

o = []
a = o.append
W, H = 960, 720
a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif">')
a('<title>The composition wagon: a genomic test report as standard sections, with the PDF still on board</title>')
a(f'<rect width="{W}" height="{H}" fill="#fff"/>')
a(f'<text x="480" y="36" text-anchor="middle" font-size="22" font-weight="bold" fill="{INK}">The composition wagon</text>')
a(f'<text x="480" y="60" text-anchor="middle" font-size="13" fill="{MUTED}">A human-readable report in standard compartments, with the PDF still on board</text>')

# wagon body
X0, Y0, X1, Y1 = 50, 78, 910, 452
a(f'<rect x="{X0}" y="{Y0}" width="{X1 - X0}" height="{Y1 - Y0}" rx="8" fill="#fff" stroke="{DOC}" stroke-width="3"/>')
a(f'<rect x="{X0}" y="{Y0}" width="{X1 - X0}" height="30" rx="8" fill="{DOC}"/>')
a(f'<rect x="{X0}" y="{Y0 + 20}" width="{X1 - X0}" height="10" fill="{DOC}"/>')
a(f'<text x="480" y="{Y0 + 21}" text-anchor="middle" font-size="14" font-weight="bold" fill="#fff" letter-spacing="2">COMPOSITION · GENOMIC TEST REPORT</text>')

# document header: who, what, and who signed it off
hy = Y0 + 40
a(f'<rect x="{X0 + 16}" y="{hy}" width="{X1 - X0 - 32}" height="58" rx="4" fill="{DOC_LIGHT}"/>')
a(f'<text x="{X0 + 28}" y="{hy + 18}" font-size="12" font-weight="bold" fill="{INK}">Header</text>')
for i, t in enumerate(["Patient: name, NHS Number, date of birth", "Requested by: clinician, organisation"]):
    a(f'<text x="{X0 + 110}" y="{hy + 18 + i * 18}" font-size="11" fill="{INK}">{t}</text>')
for i, t in enumerate(["Reporting laboratory, laboratory number, date", "Authorised by: clinical scientist (attester)"]):
    a(f'<text x="{X0 + 410}" y="{hy + 18 + i * 18}" font-size="11" fill="{INK}">{t}</text>')
a(f'<text x="{X0 + 110}" y="{hy + 52}" font-size="10" fill="{MUTED}">metadata the depot files the document by; the attester is what makes it a signed report</text>')

# sections
cols = [X0 + 28, X0 + 220, X0 + 500, X0 + 610]
ty = hy + 82
for x, t in zip(cols, ["Section", "What the reader sees", "Code", "Structured data behind it (option 3)"]):
    a(f'<text x="{x}" y="{ty}" font-size="11" font-weight="bold" fill="{MUTED}">{t}</text>')
a(f'<line x1="{X0 + 16}" y1="{ty + 7}" x2="{X1 - 16}" y2="{ty + 7}" stroke="{DOC}" stroke-width="1.5"/>')
rows = [
    ("Referral", "Why the test was requested", "LOINC 42349-1", "ServiceRequest, Condition"),
    ("Specimen", "What was tested", "SNOMED 123038009", "Specimen (SNOMED CT)"),
    ("Result summary", "The headline result", "LOINC 51968-6", "DiagnosticReport"),
    ("Results", "The variants found, as a table", "LOINC 69548-6", "Variant Observations (LOINC)"),
    ("Interpretation", "What the result means", "local code", "Implication Observations"),
    ("Recommendations", "What should happen next", "LOINC 62385-0", "Task"),
    ("Methodology", "How it was done, and its limits", "local code", "Genomic study, panel"),
    ("Annotations", "Additional comments", "LOINC 48767-8", "narrative only"),
    ("Presented form", "The PDF copy of the report", "LOINC 77599-9", "DocumentReference, Binary"),
]
for i, (sec, reader, code, data) in enumerate(rows):
    y = ty + 26 + i * 25
    if i % 2 == 0:
        a(f'<rect x="{X0 + 16}" y="{y - 16}" width="{X1 - X0 - 32}" height="25" fill="#f6fbfb"/>')
    a(f'<text x="{cols[0]}" y="{y}" font-size="12" font-weight="bold" fill="{INK}">{sec}</text>')
    a(f'<text x="{cols[1]}" y="{y}" font-size="11" fill="{INK}">{reader}</text>')
    a(f'<text x="{cols[2]}" y="{y}" font-size="10" fill="{MUTED}" {MONO}>{code}</text>')
    a(f'<text x="{cols[3]}" y="{y}" font-size="11" fill="{MUTED if data == "narrative only" else INK}">{data}</text>')
    if sec == "Presented form":
        a(f'<rect x="{cols[1] + 182}" y="{y - 13}" width="36" height="17" rx="3" fill="#c8102e"/>')
        a(f'<text x="{cols[1] + 200}" y="{y}" text-anchor="middle" font-size="10" font-weight="bold" fill="#fff">PDF</text>')

# wheels and track
for cx in (130, 200, 760, 830):
    a(f'<circle cx="{cx}" cy="{Y1 + 6}" r="17" fill="{INK}"/>')
a(f'<line x1="30" y1="{Y1 + 22}" x2="930" y2="{Y1 + 22}" stroke="{DOC}" stroke-width="4"/>')


def box(x, y, w, h, colour, title, pairs):
    a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#fff" stroke="{colour}" stroke-width="3"/>')
    a(f'<text x="{x + w / 2}" y="{y + 26}" text-anchor="middle" font-size="14" font-weight="bold" fill="{colour}">{title}</text>')
    for i, (k, v) in enumerate(pairs):
        yy = y + 54 + i * 24
        a(f'<text x="{x + 22}" y="{yy}" font-size="12" fill="{MUTED}">{k} →</text>')
        a(f'<text x="{x + 148}" y="{yy}" font-size="11" font-weight="bold" fill="{INK}" {MONO}>{v}</text>')


BY = 500
box(50, BY, 420, 160, V2, "Arrives in the message (HL7 v2)", [
    ("Header", "PID, ORC, OBR"),
    ("Narrative", "OBX-5 (ED) text/html"),
    ("PDF", "OBX-5 (ED) application/pdf"),
    ("Results", "OBX, LOINC in OBX-3"),
])
box(490, BY, 420, 160, DOC, "Leaves in the document (FHIR Document)", [
    ("Header", "Composition, attester"),
    ("Section", "section.title, section.code"),
    ("Narrative", "section.text (XHTML)"),
    ("PDF", "Presented form section"),
    ("Results", "section.entry (option 3)"),
])
a(f'<text x="480" y="{BY + 196}" text-anchor="middle" font-size="13" font-weight="bold" fill="{DOC}">Same compartments in every report: the reader finds the answer in the same place, whichever lab sent it.</text>')

a('</svg>')

def write(svg_text, name="composition_wagon"):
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
