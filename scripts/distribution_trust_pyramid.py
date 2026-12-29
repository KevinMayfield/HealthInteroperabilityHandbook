"""Generate images/distribution_trust_pyramid.svg for the Introduction (Organisations are distributed systems
too): an NHS secondary or tertiary care Trust broken down into departments, as a pyramid, with the systems each uses.

- Trust-wide, at the top: one of each, used by every department (EPR and PAS, TIE, EDMS, order comms).
- Clinical support services, in the middle: pathology, radiology and pharmacy. LIMS, RIS and PACS may be
  moved to a network for several Trusts.
- Clinical departments, at the base: emergency, outpatients, wards, theatres and critical care, maternity, and
  specialist (tertiary) services.
System names follow the index of system types in the Introduction. Indicative, not any one Trust."""

INK, MUTED = "#1d2b36", "#55636e"
BANDS = [  # top to bottom: title, fill, stroke, segments [(name, systems, shared)]; "|" splits lines
    ("Trust-wide", "#f6eef3", "#7c2855",
     [("", "EPR and PAS, Trust integration engine (TIE),|EDMS, order comms (often part of the EPR)", False)]),
    ("Clinical support services", "#eef7f6", "#00a499",
     [("Pathology", "LIMS", True),
      ("Radiology", "RIS, PACS", True),
      ("Pharmacy", "pharmacy (dispensing),|EPMA", False)]),
    ("Clinical departments", "#f3f5f6", "#425563",
     [("Emergency|department", "ED system|(often in the EPR)", False),
      ("Outpatients", "PAS, EPR,|e-RS referrals", False),
      ("Wards", "EPR, EPMA,|e-observations", False),
      ("Theatres and|critical care", "theatre and critical|care systems", False),
      ("Maternity", "maternity system", False),
      ("Specialist|services", "cancer, cardiology,|renal systems", False)]),
]

o = []
a = o.append
W, H = 1000, 650
a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif">')
a('<title>An NHS Trust as a pyramid: Trust-wide systems at the top, clinical support services, then clinical '
  'departments at the base, with the systems each uses</title>')
a(f'<rect width="{W}" height="{H}" fill="#fff"/>')
a(f'<text x="{W/2}" y="36" text-anchor="middle" font-size="22" font-weight="bold" fill="{INK}">'
  'Inside an NHS Trust: departments and their systems</text>')
a(f'<text x="{W/2}" y="60" text-anchor="middle" font-size="13" fill="{MUTED}">'
  'A secondary or tertiary care Trust: a few Trust-wide systems at the top, many departments at the base</text>')


def text(x, y, t, size=13, colour=INK, weight="normal"):
    a(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="middle" font-size="{size}" font-weight="{weight}" '
      f'fill="{colour}">{t}</text>')


top, base, cx = 90, 590, W / 2
apex_half, base_half = 110, 470
WEIGHTS = [1, 1.25, 1.6]
unit = (base - top) / sum(WEIGHTS)
gap = 6


def half(y):
    return apex_half + (base_half - apex_half) * (y - top) / (base - top)


for i, (title, fill, stroke, segments) in enumerate(BANDS):
    y0 = top + sum(WEIGHTS[:i]) * unit + (gap / 2 if i else 0)
    y1 = top + sum(WEIGHTS[:i + 1]) * unit - gap / 2
    pts = [(cx - half(y0), y0), (cx + half(y0), y0), (cx + half(y1), y1), (cx - half(y1), y1)]
    a('<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts) +
      f'" fill="{fill}" stroke="{stroke}" stroke-width="3" stroke-linejoin="round"/>')
    text(cx, y0 + 26, title, 16, INK, "bold")
    n = len(segments)
    sy0, sy1 = y0 + 38, y1 - 8

    def xat(k, y):
        return cx - half(y) + 2 * half(y) * k / n

    for k in range(1, n):
        a(f'<line x1="{xat(k, sy0):.1f}" y1="{sy0:.1f}" x2="{xat(k, sy1):.1f}" y2="{sy1:.1f}" stroke="{stroke}" '
          f'stroke-width="1.5" stroke-dasharray="4 3"/>')
    for k, (name, systems, shared) in enumerate(segments):
        def sx(y):
            return (xat(k, y) + xat(k + 1, y)) / 2
        names = [p for p in name.split("|") if p]
        sys_lines = systems.split("|")
        block = 18 * len(names) + 17 * len(sys_lines) + (16 if shared else 0)
        y = (sy0 + sy1) / 2 - block / 2 + 12
        for part in names:
            text(sx(y), y, part, 14, INK, "bold")
            y += 18
        for line in sys_lines:
            text(sx(y), y, line, 12.5, stroke, "bold")
            y += 17
        if shared:
            text(sx(y), y, "may move to a network", 11.5, MUTED)

a(f'<text x="{W/2}" y="{H - 30}" text-anchor="middle" font-size="11" fill="{MUTED}">'
  'Indicative, not any one Trust. LIMS, RIS and PACS may move to a pathology or imaging network for several Trusts, '
  'at ICS level.</text>')
a(f'<text x="{W/2}" y="{H - 14}" text-anchor="middle" font-size="11" fill="{MUTED}">'
  'Tertiary (specialist) Trusts add specialist services and their systems; corporate systems, such as finance and '
  'HR, are not shown.</text>')


def write(svg_text, name="distribution_trust_pyramid"):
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
