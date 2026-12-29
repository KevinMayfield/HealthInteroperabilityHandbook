"""Generate the handbook core data model wagon diagrams (chapter 5):
images/patient_wagon.svg, encounter_wagon.svg, servicerequest_wagon.svg, diagnosticreport_wagon.svg.

Same layout as the specimen wagon (chapter 1): the wagon and its labels, then where each label
goes when the wagon is pulled by FHIR or by HL7 v2. Values are examples.
"""

INK, MUTED = "#1d2b36", "#55636e"
WAGON, WAGON_FILL, FHIR, V2 = "#7c2855", "#f3e9ee", "#0072ce", "#ed8b00"
MONO = 'font-family="Menlo, Consolas, monospace"'

WAGONS = {
    "patient_wagon": {
        "title": "The patient wagon",
        "subtitle": "Who the train is for: two numbers, each with the organisation that issued it",
        "band": "PATIENT  ·  HL7 v2 PID",
        "rows": [
            ("NHS Number", "9000000009", "national, from PDS; with its verification status"),
            ("MRN", "M123456  (REM)", "the hospital's own number, with its ODS code"),
            ("Name", "SMITH, Jane", ""),
            ("Date of birth", "1970-01-01", ""),
            ("Sex", "F", ""),
        ],
        "fhir": [("NHS Number", "Patient.identifier"), ("MRN", "identifier: type MR, assigner"),
                 ("Name", "Patient.name"), ("Date of birth", "Patient.birthDate"), ("Sex", "Patient.gender")],
        "v2": [("NHS Number", "PID-3  (type NH)"), ("MRN", "PID-3  (type MR, CX.4)"),
               ("Name", "PID-5"), ("Date of birth", "PID-7"), ("Sex", "PID-8")],
        "footer": "Send both numbers. The MRN is the second check when an NHS Number is wrong or missing.",
    },
    "encounter_wagon": {
        "title": "The encounter wagon",
        "subtitle": "Which period of care the order belongs to",
        "band": "ENCOUNTER  ·  HL7 v2 PV1",
        "rows": [
            ("Spell number", "SP123456  (REM)", "Hospital Provider Spell Number, with its ODS code"),
            ("Patient class", "O", "outpatient (I inpatient, E emergency)"),
            ("Patient", "→ the patient wagon", ""),
        ],
        "fhir": [("Spell number", "Encounter.identifier (AN)"), ("Patient class", "Encounter.class"),
                 ("Patient", "Encounter.subject")],
        "v2": [("Spell number", "PV1-19  (type AN)"), ("Patient class", "PV1-2"),
               ("Patient", "PID in the same message")],
        "footer": "One spell, many orders: the spell number ties radiology, pathology and genomics together.",
    },
    "servicerequest_wagon": {
        "title": "The service request wagon",
        "subtitle": "The order: what is asked for, by whom, and the numbers that close the loop",
        "band": "SERVICE REQUEST  ·  HL7 v2 ORC / OBR",
        "rows": [
            ("Order Placer Number", "ORD-0001  (REM)", "the consignment number, quoted on every reply"),
            ("Filler Order Number", "LAB-9001  (699C0)", "added by the laboratory"),
            ("Placer Group Number", "GRP-01  (REM)", "tests ordered together"),
            ("Test code", "R210", "National Genomic Test Directory"),
            ("Requester", "C1234567, REM", "health professional and ODS codes"),
            ("Parent order", "LAB-9001", "for orders the laboratory raises"),
        ],
        "fhir": [("Order Placer No.", "identifier (type PLAC)"), ("Filler Order No.", "identifier (type FILL)"),
                 ("Placer Group No.", "ServiceRequest.requisition"), ("Test code", "ServiceRequest.code"),
                 ("Requester", "ServiceRequest.requester"), ("Parent order", "basedOn (type FILL)")],
        "v2": [("Order Placer No.", "ORC-2 / OBR-2"), ("Filler Order No.", "ORC-3 / OBR-3"),
               ("Placer Group No.", "ORC-4"), ("Test code", "OBR-4"),
               ("Requester", "ORC-12, ORC-21"), ("Parent order", "ORC-8 Parent")],
        "footer": "Every message about this order quotes the Order Placer Number, with the ODS code of its issuer.",
    },
    "diagnosticreport_wagon": {
        "title": "The diagnostic report wagon",
        "subtitle": "The answer: which order it answers, its status, and the results behind it",
        "band": "DIAGNOSTIC REPORT  ·  HL7 v2 OBR / OBX",
        "rows": [
            ("Filler Order Number", "LAB-9001  (699C0)", "the laboratory's reference"),
            ("Answers order", "ORD-0001  (REM)", "the Order Placer Number: closes the loop"),
            ("Test code", "R210", "the same code as the order"),
            ("Status", "F", "final (P preliminary, C corrected)"),
            ("Results", "OBX ...", "coded in LOINC or SNOMED CT"),
            ("Report PDF", "application/pdf", "the signed report, if sent"),
        ],
        "fhir": [("Filler Order No.", "identifier (type FILL)"), ("Answers order", "basedOn (type PLAC)"),
                 ("Test code", "DiagnosticReport.code"), ("Status", "DiagnosticReport.status"),
                 ("Results", "result → Observation"), ("Report PDF", "presentedForm")],
        "v2": [("Filler Order No.", "OBR-3"), ("Answers order", "OBR-2"),
               ("Test code", "OBR-4"), ("Status", "OBR-25"),
               ("Results", "OBX segments"), ("Report PDF", "OBX-5 (ED)")],
        "footer": "Without the Order Placer Number the report is unsolicited: it can only be matched to the patient.",
    },
}


def draw(spec):
    o = []
    a = o.append
    rows, n = spec["rows"], max(len(spec["fhir"]), len(spec["v2"]))
    wagon_h = 62 + 26 * len(rows)
    box_y = 84 + wagon_h + 50
    box_h = 46 + 26 * n
    H = box_y + box_h + 64
    a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 {H}" font-family="Helvetica, Arial, sans-serif">')
    a(f'<title>{spec["title"]}: {spec["subtitle"]}</title>')
    a(f'<rect width="960" height="{H}" fill="#fff"/>')
    a(f'<text x="480" y="36" text-anchor="middle" font-size="22" font-weight="bold" fill="{INK}">{spec["title"].capitalize() if False else spec["title"][0].upper() + spec["title"][1:]}</text>')
    a(f'<text x="480" y="60" text-anchor="middle" font-size="13" fill="{MUTED}">{spec["subtitle"]}</text>')
    # wagon
    X0, W = 130, 700
    a(f'<rect x="{X0}" y="84" width="{W}" height="{wagon_h}" rx="8" fill="{WAGON_FILL}" stroke="{WAGON}" stroke-width="3"/>')
    a(f'<rect x="{X0}" y="84" width="{W}" height="30" rx="8" fill="{WAGON}"/>')
    a(f'<rect x="{X0}" y="104" width="{W}" height="10" fill="{WAGON}"/>')
    a(f'<text x="480" y="105" text-anchor="middle" font-size="14" font-weight="bold" fill="#fff" letter-spacing="2">{spec["band"]}</text>')
    for i, (label, value, note) in enumerate(rows):
        y = 146 + i * 26
        a(f'<text x="{X0 + 24}" y="{y}" font-size="12" font-weight="bold" fill="{INK}">{label}</text>')
        a(f'<text x="{X0 + 190}" y="{y}" font-size="12" fill="{INK}" {MONO}>{value}</text>')
        if note:
            a(f'<text x="{X0 + 380}" y="{y}" font-size="11" fill="{MUTED}">{note}</text>')
    wy = 84 + wagon_h
    for cx in (X0 + 60, X0 + 140, X0 + W - 140, X0 + W - 60):
        a(f'<circle cx="{cx}" cy="{wy + 8}" r="13" fill="{INK}"/>')
    a(f'<line x1="{X0 - 30}" y1="{wy + 22}" x2="{X0 + W + 30}" y2="{wy + 22}" stroke="{WAGON}" stroke-width="4"/>')

    # mapping boxes
    def box(x, colour, title, pairs):
        a(f'<rect x="{x}" y="{box_y}" width="400" height="{box_h}" rx="8" fill="#fff" stroke="{colour}" stroke-width="2.5"/>')
        a(f'<text x="{x + 200}" y="{box_y + 24}" text-anchor="middle" font-size="13" font-weight="bold" fill="{colour}">{title}</text>')
        for i, (k, v) in enumerate(pairs):
            y = box_y + 52 + i * 26
            a(f'<text x="{x + 18}" y="{y}" font-size="12" fill="{MUTED}">{k} →</text>')
            a(f'<text x="{x + 168}" y="{y}" font-size="11.5" font-weight="bold" fill="{INK}" {MONO}>{v}</text>')

    box(70, FHIR, "Pulled by FHIR (electric)", spec["fhir"])
    box(490, V2, "Pulled by HL7 v2 (diesel)", spec["v2"])
    a(f'<text x="480" y="{box_y + box_h + 24}" text-anchor="middle" font-size="12" fill="{MUTED}">Same labels, same meaning, in either format. Values are examples.</text>')
    a(f'<text x="480" y="{H - 14}" text-anchor="middle" font-size="12" font-weight="bold" fill="{WAGON}">{spec["footer"]}</text>')
    a('</svg>')
    return "\n".join(o)


def write(svg_text, name):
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
    for name, spec in WAGONS.items():
        write(draw(spec), name)
