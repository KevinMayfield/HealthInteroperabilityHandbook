"""Generate the handbook diagram images/document_train_marshalling.svg: message trains marshalled into document trains at the depot."""

INK, MUTED, FAINT = "#1d2b36", "#55636e", "#8a8f94"
WAGON_FILL, WAGON_EDGE, SLEEPER = "#f3e9ee", "#7c2855", "#c9a3b6"
FHIR, V2, DOC = "#0072ce", "#ed8b00", "#00a499"

o = []
a = o.append
W, H = 960, 790
a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif">')
a('<title>Marshalling the document train: message trains re-formed as PDF, HTML or HTML plus structured document trains for the shared care record</title>')
a(f'<rect width="{W}" height="{H}" fill="#fff"/>')
a(f'<text x="480" y="36" text-anchor="middle" font-size="22" font-weight="bold" fill="{INK}">Marshalling the document train</text>')
a(f'<text x="480" y="60" text-anchor="middle" font-size="13" fill="{MUTED}">At the depot, each message train is re-formed into a document train for the shared care record</text>')


def track(x1, x2, y, colour=WAGON_EDGE):
    a(f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="{colour}" stroke-width="4"/>')
    a(f'<line x1="{x1}" y1="{y + 12}" x2="{x2}" y2="{y + 12}" stroke="{colour}" stroke-width="4"/>')
    for x in range(x1 + 10, x2, 30):
        a(f'<line x1="{x}" y1="{y - 4}" x2="{x}" y2="{y + 16}" stroke="{SLEEPER}" stroke-width="3"/>')


def wheels(x, w, ybase):
    for cx in (x + 14, x + w - 14):
        a(f'<circle cx="{cx}" cy="{ybase - 12}" r="8" fill="{INK}"/>')


def coupling(x, ybase):
    a(f'<line x1="{x}" y1="{ybase - 28}" x2="{x + 6}" y2="{ybase - 28}" stroke="{INK}" stroke-width="3"/>')


def wagon(x, ybase, title, sub, w=76):
    """Standard labelled wagon (as in the changeover diagram). ybase = rail y."""
    y = ybase - 70
    a(f'<rect x="{x}" y="{y}" width="{w}" height="52" rx="4" fill="{WAGON_FILL}" stroke="{WAGON_EDGE}" stroke-width="2.5"/>')
    a(f'<text x="{x + w / 2}" y="{y + 23}" text-anchor="middle" font-size="12" font-weight="bold" fill="{INK}">{title}</text>')
    a(f'<text x="{x + w / 2}" y="{y + 40}" text-anchor="middle" font-size="10" fill="{MUTED}">{sub}</text>')
    wheels(x, w, ybase)
    return x + w


def pdf_container(x, ybase, w=96):
    """Sealed container: the PDF, readable only once opened."""
    y = ybase - 74
    a(f'<rect x="{x}" y="{y}" width="{w}" height="56" rx="3" fill="#6b747c" stroke="{INK}" stroke-width="2"/>')
    for dx in range(12, w, 14):
        a(f'<line x1="{x + dx}" y1="{y + 4}" x2="{x + dx}" y2="{y + 52}" stroke="#58616a" stroke-width="2"/>')
    a(f'<rect x="{x + 22}" y="{y + 14}" width="52" height="24" rx="3" fill="#c8102e"/>')
    a(f'<text x="{x + 48}" y="{y + 31}" text-anchor="middle" font-size="13" font-weight="bold" fill="#fff">PDF</text>')
    a(f'<text x="{x + w / 2}" y="{y + 50}" text-anchor="middle" font-size="9" fill="#fff">sealed</text>')
    wheels(x, w, ybase)
    return x + w


def html_container(x, ybase, w=96):
    """Open container with standard compartments: the document's sections."""
    y = ybase - 74
    a(f'<rect x="{x}" y="{y}" width="{w}" height="56" rx="3" fill="#fff" stroke="{FHIR}" stroke-width="2.5"/>')
    a(f'<rect x="{x}" y="{y}" width="{w}" height="15" rx="3" fill="{FHIR}"/>')
    a(f'<text x="{x + w / 2}" y="{y + 11}" text-anchor="middle" font-size="10" font-weight="bold" fill="#fff">Composition</text>')
    for i, s in enumerate(["Findings", "Conclusion", "Comments"]):
        yy = y + 26 + i * 11
        a(f'<rect x="{x + 6}" y="{yy - 7}" width="{w - 12}" height="9" fill="#eaf2fb"/>')
        a(f'<text x="{x + 10}" y="{yy}" font-size="8" fill="{INK}">{s}</text>')
    wheels(x, w, ybase)
    return x + w


def loco(x, ybase, colour, label, sub=None, w=96, kind=None):
    y = ybase - 70
    a(f'<rect x="{x}" y="{y}" width="{w}" height="52" rx="6" fill="{colour}"/>')
    a(f'<rect x="{x + w - 26}" y="{y + 8}" width="18" height="14" rx="2" fill="#ffffff" opacity="0.8"/>')
    ty = y + 30 if sub is None else y + 36
    fs = 13 if sub is None else 11
    a(f'<text x="{x + (w - 26) / 2 + 2}" y="{ty}" text-anchor="middle" font-size="{fs}" font-weight="bold" fill="#fff">{label}</text>')
    if sub:
        a(f'<text x="{x + w / 2}" y="{y + 48}" text-anchor="middle" font-size="9" fill="#fff">{sub}</text>')
    wheels(x, w, ybase)
    if kind == "electric":
        a(f'<polyline points="{x + 30},{y} {x + 20},{y - 6} {x + 40},{y - 12}" fill="none" stroke="{INK}" stroke-width="2.5"/>')
    if kind == "diesel":
        for dx, dy, r in ((20, -8, 5), (14, -20, 7), (6, -34, 9)):
            a(f'<circle cx="{x + dx}" cy="{y + dy}" r="{r}" fill="#b8bec4"/>')
    return x + w


def train(x, ybase, parts):
    for i, p in enumerate(parts):
        kind, args = p[0], p[1:]
        x = {"wagon": wagon, "pdf": pdf_container, "html": html_container, "loco": loco}[kind](x, ybase, *args)
        if i < len(parts) - 1:
            coupling(x, ybase)
            x += 6
    return x


# --- arriving message trains -------------------------------------------------
a(f'<text x="40" y="88" font-size="13" font-weight="bold" fill="{MUTED}">Messages in: message trains arrive from the running line</text>')
a(f'<line x1="30" y1="104" x2="470" y2="104" stroke="{INK}" stroke-width="2"/>')
track(30, 540, 186)
train(60, 186, [("wagon", "Patient", "NHS Number"), ("wagon", "Report", "text/html, PDF"),
                ("wagon", "Results", "LOINC"), ("loco", FHIR, "Message", "FHIR", 96, "electric")])
track(30, 540, 306)
train(60, 306, [("wagon", "Patient", "NHS Number"), ("wagon", "Report", "text/html, PDF"),
                ("wagon", "Results", "LOINC"), ("loco", V2, "Message", "HL7 v2 ORU_R01", 96, "diesel")])

# marshalling yard
YX, YY, YW, YH = 580, 132, 340, 178
a(f'<rect x="{YX}" y="{YY}" width="{YW}" height="{YH}" rx="10" fill="#fff4e5" stroke="{V2}" stroke-width="3"/>')
a(f'<text x="{YX + YW / 2}" y="{YY + 30}" text-anchor="middle" font-size="15" font-weight="bold" fill="{INK}">Marshalling yard</text>')
a(f'<text x="{YX + YW / 2}" y="{YY + 48}" text-anchor="middle" font-size="12" fill="{MUTED}">the depot gate: messages in, documents out</text>')
for i, t in enumerate(["Uncouples the wagons the depot needs", "Takes the PDF from the message, or builds",
                       "it from the attested text/html", "Re-forms them as one of three document trains"]):
    bullet = i != 2
    if bullet:
        a(f'<text x="{YX + 22}" y="{YY + 84 + i * 20}" font-size="12" fill="{INK}">•</text>')
    a(f'<text x="{YX + 32}" y="{YY + 84 + i * 20}" font-size="12" fill="{INK}">{t}</text>')
for ty in (152, 272):
    a(f'<path d="M548 {ty} l18 0" stroke="{INK}" stroke-width="3" fill="none"/>')
    a(f'<path d="M562 {ty - 6} l8 6 l-8 6" fill="{INK}"/>')

# --- document trains ----------------------------------------------------------
a(f'<line x1="30" y1="346" x2="930" y2="346" stroke="#d8dde1" stroke-width="2"/>')
a(f'<text x="40" y="376" font-size="13" font-weight="bold" fill="{MUTED}">Documents out: document trains leave for the shared care record</text>')

DX = 790  # depot
a(f'<rect x="{DX}" y="400" width="140" height="300" rx="6" fill="#eef1f4" stroke="{INK}" stroke-width="3"/>')
a(f'<path d="M{DX - 8} 402 L{DX + 70} 366 L{DX + 148} 402 z" fill="{INK}"/>')
a(f'<text x="{DX + 70}" y="428" text-anchor="middle" font-size="13" font-weight="bold" fill="{INK}">Depot</text>')
a(f'<text x="{DX + 70}" y="444" text-anchor="middle" font-size="11" fill="{MUTED}">shared care record</text>')

rows = [
    (482, "1. PDF", ["The report as a sealed PDF,", "with metadata on the outside.", "Extracted from the message,", "or built from its text/html."],
     [("wagon", "Metadata", "patient, type"), ("pdf",)]),
    (582, "2. HTML", ["FHIR Document or CDA:", "readable sections, metadata", "only. Needs text/html in", "the message."],
     [("wagon", "Metadata", "patient, type"), ("html",)]),
    (682, "3. HTML + structured", ["The same document, plus", "structured clinical content", "labelled with LOINC and", "SNOMED CT."],
     [("wagon", "Metadata", "patient, type"), ("html",), ("wagon", "Results", "LOINC"), ("wagon", "Diagnosis", "SNOMED CT")]),
]
for ybase, title, lines, parts in rows:
    track(250, DX, ybase, colour=DOC)
    a(f'<text x="40" y="{ybase - 70}" font-size="14" font-weight="bold" fill="{INK}">{title}</text>')
    for i, l in enumerate(lines):
        a(f'<text x="40" y="{ybase - 52 + i * 14}" font-size="11" fill="{MUTED}">{l}</text>')
    end = train(262, ybase, parts + [("loco", DOC, "Document", "XDS · MHD · v2", 96)])
    a(f'<rect x="{DX}" y="{ybase - 74}" width="10" height="70" fill="{INK}"/>')

# interactions strip
a(f'<rect x="30" y="724" width="900" height="56" rx="8" fill="#e6f6f5" stroke="{DOC}" stroke-width="2"/>')
a(f'<text x="480" y="747" text-anchor="middle" font-size="13" font-weight="bold" fill="{INK}">The same locomotives pull all three: XDS ITI-41 · MHD ITI-65 · HL7 v2 MDM_T02</text>')
a(f'<text x="480" y="767" text-anchor="middle" font-size="12" fill="{MUTED}">A basic shared care record tends to accept one of these; many regional shared care records accept them all</text>')

a('</svg>')

def write(svg_text, name="document_train_marshalling"):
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
