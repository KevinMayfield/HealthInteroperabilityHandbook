"""Generate images/rdx_standards.svg for the RDX introduction (Built on international standards): the standards the
RDX follows as a wall of badges, by layer. The badges are drawn here; they are not the standards bodies' logos."""

INK, MUTED = "#1d2b36", "#55636e"
BAND = {"int": "#eef3f8", "eu": "#eef5ee", "uk": "#f6eef3"}
HL7, IHE, EU, UK, NHS = "#c8102e", "#00558c", "#003399", "#7c2855", "#005eb8"

o = []
a = o.append
W, H = 960, 720
a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif">')
a('<title>The standards the Regional Diagnostic Exchange follows: international, European, and UK (NHS England and Wales)</title>')
a(f'<rect width="{W}" height="{H}" fill="#fff"/>')
a(f'<text x="{W/2}" y="36" text-anchor="middle" font-size="22" font-weight="bold" fill="{INK}">Built on published standards</text>')
a(f'<text x="{W/2}" y="60" text-anchor="middle" font-size="13" fill="{MUTED}">Each layer builds on the one above; the RDX uses one agreed data model across them all</text>')


def badge(x, y, w, colour, mark, name, sub):
    """A badge: a coloured mark (the standard's short name) above its full name."""
    a(f'<g transform="translate({x},{y})">')
    a(f'<rect x="0" y="0" width="{w}" height="104" rx="12" fill="#fff" stroke="{colour}" stroke-width="2.5"/>')
    a(f'<rect x="0" y="0" width="{w}" height="46" rx="12" fill="{colour}"/>')
    a(f'<rect x="0" y="30" width="{w}" height="16" fill="{colour}"/>')
    a(f'<text x="{w/2}" y="31" text-anchor="middle" font-size="19" font-weight="bold" fill="#fff">{mark}</text>')
    a(f'<text x="{w/2}" y="70" text-anchor="middle" font-size="12" font-weight="bold" fill="{INK}">{name}</text>')
    a(f'<text x="{w/2}" y="88" text-anchor="middle" font-size="11" fill="{MUTED}">{sub}</text>')
    a('</g>')


def band(y, h, colour, label):
    a(f'<rect x="20" y="{y}" width="{W-40}" height="{h}" rx="14" fill="{colour}"/>')
    a(f'<text x="40" y="{y+24}" font-size="13" font-weight="bold" fill="{INK}">{label}</text>')


def row(y, items, x0=40, x1=W - 40, gap=14):
    w = (x1 - x0 - gap * (len(items) - 1)) / len(items)
    for i, it in enumerate(items):
        badge(x0 + i * (w + gap), y, w, *it)


band(78, 270, BAND["int"], "International")
row(108, [
    (HL7, "HL7 v2", "HL7 Version 2", "orders and reports today"),
    (HL7, "FHIR", "HL7 FHIR R4", "messages, documents and APIs"),
    (HL7, "Genomics", "FHIR Genomics Reporting", "variants and findings"),
])
row(226, [
    (IHE, "IHE LTW", "Laboratory Testing Workflow", "from order to report"),
    (IHE, "IHE ILW", "Inter-Laboratory Workflow", "from laboratory to laboratory"),
    (IHE, "IHE MHD · XDS", "Document sharing", "shared care records"),
])
band(360, 150, BAND["eu"], "European")
row(392, [
    (EU, "EHDS", "European Health Data Space", "the EU framework for health data"),
    (EU, "EU Lab Report", "HL7 Europe Laboratory Report", "the report as a FHIR Document"),
    (EU, "EU Health Data API", "HL7 Europe Health Data API", "the RDX's FHIR APIs"),
])
band(522, 150, BAND["uk"], "UK: NHS England and Wales")
row(554, [
    (UK, "UK Core", "HL7 UK Core", "the UK's FHIR base"),
    (NHS, "NHS Genomics", "NHS England genomics", "FHIR (GOMS, UGR)"),
    (NHS, "NHS ADT", "NHS England HL7 v2 ADT", "patient and visit"),
    (UK, "DHCW ORU", "DHCW HL7 v2 ORU_R01", "laboratory reports"),
])
a(f'<text x="{W/2}" y="{H-14}" text-anchor="middle" font-size="11" font-style="italic" fill="{MUTED}">Badges drawn for this diagram; they are not the standards bodies\' logos.</text>')
a('</svg>')


def write(svg_text, name="rdx_standards"):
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
