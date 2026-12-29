"""Generate the handbook diagram images/order_entry_form.svg (chapter 22): the order entry form is
pre-populated from the EPR, then extracted into the wagons that travel on the order train.

Follows the extraction described on the NW Genomics IG Genomic Test Order page
(From Logical Model to Implementation Model, and Diagnostic Order).
"""

INK, MUTED = "#1d2b36", "#55636e"
WAGON, WAGON_FILL, FHIR, V2, PAPER, PAPER_LINE = "#7c2855", "#f3e9ee", "#0072ce", "#ed8b00", "#fbfaf6", "#d8ccae"
MONO = 'font-family="Menlo, Consolas, monospace"'

o = []
a = o.append
W, H = 960, 790
a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif">')
a('<title>The order entry form: pre-populated from the EPR, completed by the clinician, then extracted into the Patient, Encounter, Service Request, PractitionerRole, Specimen, Observation and DocumentReference wagons that travel on the order train</title>')
a(f'<rect width="{W}" height="{H}" fill="#fff"/>')
a(f'<text x="480" y="36" text-anchor="middle" font-size="22" font-weight="bold" fill="{INK}">Loading the wagons from the order form</text>')
a(f'<text x="480" y="60" text-anchor="middle" font-size="13" fill="{MUTED}">The form is pre-populated from the EPR, completed by the clinician, and each section is extracted into its wagon</text>')

# EPR API box and populate arrow
a(f'<rect x="60" y="80" width="340" height="44" rx="8" fill="#eaf2fb" stroke="{FHIR}" stroke-width="2"/>')
a(f'<text x="230" y="98" text-anchor="middle" font-size="12" font-weight="bold" fill="{INK}">EPR or data repository with a FHIR API</text>')
a(f'<text x="230" y="114" text-anchor="middle" font-size="10.5" fill="{MUTED}">e.g. following the EU Health Data API</text>')
a(f'<line x1="230" y1="124" x2="230" y2="150" stroke="{FHIR}" stroke-width="2.5"/>')
a(f'<path d="M224 144 L230 154 L236 144" fill="none" stroke="{FHIR}" stroke-width="2.5"/>')
a(f'<text x="242" y="143" font-size="11" font-weight="bold" fill="{FHIR}">pre-populate ($populate)</text>')

# the form
FX, FY, FW = 60, 156, 340
sections = [
    ("Patient", "NHS Number, MRN, name, date of birth", "Patient", "PID"),
    ("Period of care", "Hospital Provider Spell Number", "Encounter", "PV1"),
    ("The test", "Test code, reason, priority, clinical information", "ServiceRequest", "ORC, OBR, DG1, NTE"),
    ("Requester", "Clinician, professional code, organisation", "PractitionerRole", "ORC-12, ORC-21"),
    ("Specimen", "Type, body site, collected date", "Specimen", "SPM"),
    ("Ask At Order Entry", "Test-specific questions, e.g. WGS, cancer", "Observation", "OBX (NK1)"),
    ("Attachments", "Pathology report, patient summary", "DocumentReference", "OBX (ED / RP)"),
]
RH = 64
FH = 46 + RH * len(sections)
a(f'<rect x="{FX}" y="{FY}" width="{FW}" height="{FH}" rx="4" fill="{PAPER}" stroke="{PAPER_LINE}" stroke-width="2"/>')
a(f'<path d="M{FX + FW - 26} {FY} L{FX + FW} {FY + 26} L{FX + FW - 26} {FY + 26} z" fill="{PAPER_LINE}"/>')
a(f'<text x="{FX + 18}" y="{FY + 28}" font-size="14" font-weight="bold" fill="{INK}" font-family="Georgia, \'Times New Roman\', serif" letter-spacing="1">GENOMIC TEST ORDER FORM</text>')
WX = 600
for i, (title, detail, res, seg) in enumerate(sections):
    y = FY + 46 + i * RH
    cy = y + RH / 2 - 6
    a(f'<line x1="{FX + 14}" y1="{y}" x2="{FX + FW - 14}" y2="{y}" stroke="{PAPER_LINE}" stroke-width="1"/>')
    a(f'<text x="{FX + 18}" y="{y + 22}" font-size="12.5" font-weight="bold" fill="{INK}">{title}</text>')
    a(f'<text x="{FX + 18}" y="{y + 40}" font-size="10.5" fill="{MUTED}">{detail}</text>')
    for k in range(3):
        a(f'<rect x="{FX + 18 + k * 100}" y="{y + 46}" width="88" height="8" rx="2" fill="#fff" stroke="{PAPER_LINE}" stroke-width="1"/>')
    # extraction arrow
    a(f'<line x1="{FX + FW + 6}" y1="{cy}" x2="{WX - 12}" y2="{cy}" stroke="{WAGON}" stroke-width="2"/>')
    a(f'<path d="M{WX - 18} {cy - 5} L{WX - 8} {cy} L{WX - 18} {cy + 5}" fill="none" stroke="{WAGON}" stroke-width="2"/>')
    # wagon
    ww = 280
    a(f'<rect x="{WX}" y="{cy - 22}" width="{ww}" height="40" rx="4" fill="{WAGON_FILL}" stroke="{WAGON}" stroke-width="2.5"/>')
    a(f'<text x="{WX + 14}" y="{cy + 3}" font-size="13" font-weight="bold" fill="{INK}">{res}</text>')
    a(f'<text x="{WX + ww - 12}" y="{cy + 3}" text-anchor="end" font-size="11" fill="{V2}" font-weight="bold" {MONO}>{seg}</text>')
    for cx in (WX + 26, WX + ww - 26):
        a(f'<circle cx="{cx}" cy="{cy + 21}" r="6" fill="{INK}"/>')
a(f'<text x="{(FX + FW + WX) / 2}" y="{FY + 30}" text-anchor="middle" font-size="11" font-weight="bold" fill="{WAGON}">extract ($extract, or</text>')
a(f'<text x="{(FX + FW + WX) / 2}" y="{FY + 44}" text-anchor="middle" font-size="11" font-weight="bold" fill="{WAGON}">the HL7 v2 equivalent)</text>')
a(f'<text x="{WX + 140}" y="{FY + 30}" text-anchor="middle" font-size="12" font-weight="bold" fill="{INK}">The wagons</text>')
a(f'<text x="{WX + 140}" y="{FY + 44}" text-anchor="middle" font-size="10.5" fill="{MUTED}">FHIR resource, and HL7 v2 segment</text>')

# the order train
TY = FY + FH + 40
a(f'<line x1="40" y1="{TY + 30}" x2="920" y2="{TY + 30}" stroke="{WAGON}" stroke-width="4"/>')
a(f'<line x1="40" y1="{TY + 42}" x2="920" y2="{TY + 42}" stroke="{WAGON}" stroke-width="4"/>')
a(f'<rect x="740" y="{TY - 24}" width="150" height="48" rx="7" fill="{V2}"/>')
a(f'<rect x="864" y="{TY - 16}" width="18" height="14" rx="2" fill="#fff" opacity="0.8"/>')
a(f'<text x="804" y="{TY + 2}" text-anchor="middle" font-size="14" font-weight="bold" fill="#fff">Order</text>')
a(f'<text x="804" y="{TY + 17}" text-anchor="middle" font-size="9.5" fill="#fff">OML_O21 or FHIR O21</text>')
for cx in (760, 870):
    a(f'<circle cx="{cx}" cy="{TY + 26}" r="8" fill="{INK}"/>')
a(f'<text x="60" y="{TY + 4}" font-size="13" font-weight="bold" fill="{INK}">The wagons go out on the order train to the Order Filler</text>')
a(f'<text x="60" y="{TY + 20}" font-size="11" fill="{MUTED}">usually as HL7 v2 OML_O21; or as a FHIR Message O21, which mirrors it</text>')
a(f'<text x="480" y="{H - 14}" text-anchor="middle" font-size="12" font-weight="bold" fill="{WAGON}">Printed, the same form travels with the specimen. Electronically, its answers travel as the wagons.</text>')
a('</svg>')


def write(svg_text, name="order_entry_form"):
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
