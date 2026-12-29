"""Generate images/distribution_systems_matrix.svg for the Introduction (The NHS as a system of systems):
which system types each type of level 1 organisation runs.

The rows are the system types in the chapter's index; the columns are the five care settings at the base of the
pyramid (distribution_pyramid.py). A filled dot is typical; a half dot is sometimes, or provided as part of another
system. The marks are indicative: organisations differ."""

INK, MUTED, RULE = "#1d2b36", "#55636e", "#d9dee2"
L1 = "#425563"

SETTINGS = ["Primary|care", "Secondary|care", "Tertiary|care", "Social|care", "Community-|based support"]
# system type, marks per setting: 2 typical, 1 sometimes or part of another system, 0 not usually,
# 3 used, but provided at ICS level or above
ROWS = [
    ("Integration engine", [0, 2, 2, 1, 1]),
    ("Patient administration (PAS)", [1, 2, 2, 1, 1]),
    ("Electronic patient record (EPR)", [0, 2, 2, 0, 1]),
    ("GP clinical system", [2, 0, 0, 0, 1]),
    ("Community care record", [0, 0, 0, 0, 2]),
    ("Social care case management", [0, 0, 0, 2, 1]),
    ("Order comms", [2, 1, 1, 0, 1]),
    ("Laboratory (LIMS)", [0, 2, 2, 0, 0]),
    ("Radiology (RIS)", [0, 2, 2, 0, 0]),
    ("Images (PACS)", [0, 2, 2, 0, 0]),
    ("Specialist clinical systems", [0, 1, 2, 0, 0]),
    ("Prescribing and medicines (EPMA)", [0, 2, 2, 0, 1]),
    ("Pharmacy (dispensing)", [2, 2, 2, 0, 0]),
    ("Document management (EDMS)", [2, 2, 2, 2, 1]),
    ("Appointments and online services", [2, 2, 2, 1, 2]),
    ("Health Information Exchange (HIE)", [3, 3, 3, 3, 3]),
]

o = []
a = o.append
label_w, col_w, row_h = 300, 120, 34
x0, y0 = 40, 150                      # top left of the first row
W = x0 + label_w + col_w * len(SETTINGS) + 40
H = y0 + row_h * len(ROWS) + 80
a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif">')
a('<title>Which system types each type of care setting runs: primary, secondary and tertiary care, social care and '
  'community-based support</title>')
a(f'<rect width="{W}" height="{H}" fill="#fff"/>')
a(f'<text x="{W/2}" y="36" text-anchor="middle" font-size="22" font-weight="bold" fill="{INK}">Level 1: the systems in each care setting</text>')
a(f'<text x="{W/2}" y="60" text-anchor="middle" font-size="13" fill="{MUTED}">Each care setting is a system of systems; most of them run several of the same system types</text>')


def text(x, y, t, size=12, colour=INK, weight="normal", anchor="middle"):
    a(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{colour}">{t}</text>')


def cx(j):
    return x0 + label_w + col_w * j + col_w / 2


# column heads
for j, name in enumerate(SETTINGS):
    parts = name.split("|")
    for k, part in enumerate(parts):
        text(cx(j), y0 - 40 + 17 * k - (8 if len(parts) > 1 else 0) + 8, part, 13, INK, "bold")

# rows
for i, (system, marks) in enumerate(ROWS):
    top = y0 + row_h * i
    if i % 2 == 0:
        a(f'<rect x="{x0}" y="{top}" width="{label_w + col_w * len(SETTINGS)}" height="{row_h}" fill="#f6f8f9"/>')
    mid = top + row_h / 2
    text(x0 + 12, mid + 4, system, 13, INK, anchor="start")
    for j, m in enumerate(marks):
        if m == 2:
            a(f'<circle cx="{cx(j)}" cy="{mid}" r="8" fill="{L1}"/>')
        elif m == 3:
            a(f'<circle cx="{cx(j)}" cy="{mid}" r="8" fill="#fff" stroke="{L1}" stroke-width="2" stroke-dasharray="3 2"/>')
        elif m == 1:
            a(f'<circle cx="{cx(j)}" cy="{mid}" r="8" fill="#fff" stroke="{L1}" stroke-width="2"/>')
            a(f'<path d="M{cx(j)} {mid-8} A8 8 0 0 0 {cx(j)} {mid+8} Z" fill="{L1}"/>')
a(f'<line x1="{x0}" y1="{y0}" x2="{x0 + label_w + col_w * len(SETTINGS)}" y2="{y0}" stroke="{RULE}" stroke-width="1.5"/>')

# legend
ly = y0 + row_h * len(ROWS) + 36
a(f'<circle cx="{x0 + 20}" cy="{ly - 4}" r="8" fill="{L1}"/>')
text(x0 + 36, ly, "typical", 12, MUTED, anchor="start")
a(f'<circle cx="{x0 + 120}" cy="{ly - 4}" r="8" fill="#fff" stroke="{L1}" stroke-width="2"/>')
a(f'<path d="M{x0 + 120} {ly - 12} A8 8 0 0 0 {x0 + 120} {ly + 4} Z" fill="{L1}"/>')
text(x0 + 136, ly, "sometimes, or part of another system", 12, MUTED, anchor="start")
a(f'<circle cx="{x0 + 420}" cy="{ly - 4}" r="8" fill="#fff" stroke="{L1}" stroke-width="2" stroke-dasharray="3 2"/>')
text(x0 + 436, ly, "used, but provided at ICS level or above", 12, MUTED, anchor="start")
text(x0 + label_w + col_w * len(SETTINGS), ly, "Indicative: organisations differ", 12, MUTED, anchor="end")


def write(svg_text, name="distribution_systems_matrix"):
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
