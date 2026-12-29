"""Generate the handbook diagram images/specimen_journey_gs1.svg: the specimen journey from sample to result, with the GS1 scan at each step.

The nine steps follow the journey described on page 12 of GS1 UK, "The Management of
Pathology using GS1 Standards". The drawing and the GS1 key at each step are our own.
"""

INK, MUTED = "#1d2b36", "#55636e"
SPEC, INFO = "#7c2855", "#0072ce"
MONO = 'font-family="Menlo, Consolas, monospace"'

o = []
a = o.append
W, H = 960, 570
a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif">')
a('<title>From sample to result: the specimen journey, with a GS1 scan at each handover</title>')
a(f'<rect width="{W}" height="{H}" fill="#fff"/>')
a(f'<text x="480" y="36" text-anchor="middle" font-size="22" font-weight="bold" fill="{INK}">From sample to result</text>')
a(f'<text x="480" y="60" text-anchor="middle" font-size="13" fill="{MUTED}">Each handover is a scan; the barcode carries the same identifier from the ward to the result</text>')

R1, R2 = 210, 320          # the two rows of the line
XS = [90, 285, 480, 675, 870]

# the line: row 1 left to right, a curve, row 2 right to left
a(f'<path d="M{XS[0]} {R1} H{XS[4]} C {XS[4] + 70} {R1}, {XS[4] + 70} {R2}, {XS[4]} {R2} H{XS[1]}" '
  f'fill="none" stroke="{SPEC}" stroke-width="8" stroke-linecap="round"/>')
# the information part of the journey (results to the record and clinician) in blue
a(f'<path d="M{XS[3]} {R2} H{XS[1]}" fill="none" stroke="{INFO}" stroke-width="8" stroke-linecap="round"/>')


def barcode(x, y):
    a(f'<rect x="{x - 15}" y="{y - 10}" width="30" height="20" rx="2" fill="#fff" stroke="{INK}" stroke-width="1.5"/>')
    for i, w in enumerate([2, 1, 2, 1, 1, 2, 1, 2, 1]):
        a(f'<rect x="{x - 11 + i * 2.6:.1f}" y="{y - 7}" width="{w}" height="14" fill="{INK}"/>')


def chip(x, y, text, colour):
    w = 10 + 6.8 * len(text)
    a(f'<rect x="{x - w / 2}" y="{y}" width="{w}" height="18" rx="9" fill="{colour}"/>')
    a(f'<text x="{x}" y="{y + 13}" text-anchor="middle" font-size="10.5" font-weight="bold" fill="#fff" {MONO}>{text}</text>')


def stop(n, x, y, title, lines, scan, key, colour, above):
    a(f'<circle cx="{x}" cy="{y}" r="15" fill="#fff" stroke="{colour}" stroke-width="5"/>')
    a(f'<text x="{x}" y="{y + 5}" text-anchor="middle" font-size="13" font-weight="bold" fill="{colour}">{n}</text>')
    d = -1 if above else 1
    by = y + d * 42
    if scan:
        barcode(x, by)
    ty = y + d * (70 if scan else 40)
    if above:
        ty -= 14 * len(lines) + 22
    a(f'<text x="{x}" y="{ty}" text-anchor="middle" font-size="12.5" font-weight="bold" fill="{INK}">{title}</text>')
    for i, t in enumerate(lines):
        a(f'<text x="{x}" y="{ty + 15 + i * 13}" text-anchor="middle" font-size="10.5" fill="{MUTED}">{t}</text>')
    if key:
        chip(x, ty + 15 + len(lines) * 13 - 4, key, colour)


stops_row1 = [
    (1, "Sample taken", ["patient wristband", "scanned"], True, "GSRN"),
    (2, "Order raised", ["in the EPR, under", "the patient record"], False, None),
    (3, "Labelled", ["barcode attached", "to the sample"], True, "GIAI"),
    (4, "Picked up", ["box scanned", "by the courier"], True, "SSCC"),
    (5, "Dropped off", ["box scanned", "at the laboratory"], True, "SSCC + GLN"),
]
for (n, t, lines, scan, key), x in zip(stops_row1, XS):
    stop(n, x, R1, t, lines, scan, key, SPEC, True)

stops_row2 = [
    (6, XS[4], "Into the workflow", ["sample scanned and", "tracked through the lab"], True, "GIAI", SPEC),
    (7, XS[3], "Results recorded", ["against the patient,", "from the barcode"], True, "GIAI", SPEC),
    (8, XS[2], "Posted to the record", ["matched by the barcode", "or reference number"], False, None, INFO),
    (9, XS[1], "Clinician alerted", ["linked to the record", "and the result"], False, None, INFO),
]
for n, x, t, lines, scan, key, colour in stops_row2:
    stop(n, x, R2, t, lines, scan, key, colour, False)

# legend
LY = 498
a(f'<line x1="70" y1="{LY}" x2="110" y2="{LY}" stroke="{SPEC}" stroke-width="8" stroke-linecap="round"/>')
a(f'<text x="120" y="{LY + 4}" font-size="11" fill="{INK}">The specimen: physical handovers</text>')
a(f'<line x1="330" y1="{LY}" x2="370" y2="{LY}" stroke="{INFO}" stroke-width="8" stroke-linecap="round"/>')
a(f'<text x="380" y="{LY + 4}" font-size="11" fill="{INK}">The result: back to the record and the clinician</text>')
barcode(660, LY)
a(f'<text x="684" y="{LY + 4}" font-size="11" fill="{INK}">a scan, and a tracking event</text>')
a(f'<text x="480" y="{H - 30}" text-anchor="middle" font-size="10.5" fill="{MUTED}">Journey after GS1 UK, The Management of Pathology using GS1 Standards (p. 12). GS1 keys as described in chapter 10:</text>')
a(f'<text x="480" y="{H - 15}" text-anchor="middle" font-size="10.5" fill="{MUTED}">GSRN patient wristband, GIAI specimen carrier, SSCC shipping box, GLN location.</text>')

a('</svg>')


def write(svg_text, name="specimen_journey_gs1"):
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
