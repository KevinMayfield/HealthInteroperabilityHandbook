"""Generate images/distribution_pyramid.svg for the Introduction (The NHS as a system of systems): the levels as a pyramid.

- Level 1, care settings, at the base: primary, secondary and tertiary care, social care and community-based support.
- Level 2, Integrated Care Systems: shared care records and shared diagnostics.
- Level 3, region: genomics (RIE, Genomic LIMS, operational data platform).
- Level 4, national: NHS England services, few, at the top.
The pyramid shows the scope of each level, not containment.

Indicative numbers of organisations in England, 2026: 36 ICBs since the April 2026 mergers (42 before),
7 NHS England regions and 7 Genomic Laboratory Hubs, about 200 NHS trusts (King's Fund, mid 2025), about 6,200
GP practices (King's Fund, mid 2025) and 153 local authorities with social care responsibilities."""

INK, MUTED = "#1d2b36", "#55636e"
LEVELS = [  # top to bottom: title, examples, fill, stroke
    ("Level 4: national", "NHS England: directories,|e-RS, EPS,|HIE (operational data platforms)", "#f6eef3", "#7c2855"),
    ("Level 3: region", "Genomics: RIE, Genomic LIMS, HIE (operational data platform)", "#eef7f6", "#00a499"),
    ("Level 2: Integrated Care System", "HIE (shared care records, operational data platforms), shared RIS, PACS and LIMS", "#eef4fb", "#0072ce"),
    ("Level 1: care settings", "", "#f3f5f6", "#425563"),
]
COUNTS = [  # beside each upper band, top to bottom: indicative numbers of organisations
    ["1", "national"],
    ["7 regions", "7 Genomic Laboratory Hubs"],
    ["36 ICSs", "about 5 a region"],
]
SETTINGS = [  # the base, split into care settings: name (| splits lines), example, indicative number
    ("Primary|care", "GP practices", "about 6,200"),
    ("Secondary|care", "NHS Trusts", "about 200 trusts"),
    ("Tertiary|care", "specialist centres", "within the trusts"),
    ("Social|care", "local authorities", "153"),
    ("Community-|based support", "community services", "many providers"),
]

o = []
a = o.append
W, H = 1000, 650
a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif">')
a('<title>Distribution levels as a pyramid: care settings at the base, then ICS, region and national services at the top</title>')
a(f'<rect width="{W}" height="{H}" fill="#fff"/>')
a(f'<text x="{W/2}" y="36" text-anchor="middle" font-size="22" font-weight="bold" fill="{INK}">Systems of systems: four levels</text>')
a(f'<text x="{W/2}" y="60" text-anchor="middle" font-size="13" fill="{MUTED}">Four levels of scope: many organisations at the base, one at the top</text>')


def text(x, y, t, size=13, colour=INK, weight="normal"):
    a(f'<text x="{x}" y="{y}" text-anchor="middle" font-size="{size}" font-weight="{weight}" fill="{colour}">{t}</text>')


top, base, cx = 90, 590, W / 2
apex_half, base_half = 80, 470       # half widths at the very top and the base
WEIGHTS = [1, 1, 1, 1.6]             # the base is taller, to hold the care settings
unit = (base - top) / sum(WEIGHTS)
gap = 6


def half(y):
    return apex_half + (base_half - apex_half) * (y - top) / (base - top)


for i, (title, examples, fill, stroke) in enumerate(LEVELS):
    y0 = top + sum(WEIGHTS[:i]) * unit + (gap / 2 if i else 0)
    y1 = top + sum(WEIGHTS[:i + 1]) * unit - gap / 2
    pts = [(cx - half(y0), y0), (cx + half(y0), y0), (cx + half(y1), y1), (cx - half(y1), y1)]
    a('<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts) +
      f'" fill="{fill}" stroke="{stroke}" stroke-width="3" stroke-linejoin="round"/>')
    mid = (y0 + y1) / 2
    if i == len(LEVELS) - 1:  # the base: title, then one segment per care setting
        text(cx, y0 + 26, title, 16, INK, "bold")
        sy0, sy1 = y0 + 40, y1 - 10
        n = len(SETTINGS)
        def xat(k, y):
            return cx - half(y) + 2 * half(y) * k / n
        for k in range(1, n):
            a(f'<line x1="{xat(k, sy0):.1f}" y1="{sy0:.1f}" x2="{xat(k, sy1):.1f}" y2="{sy1:.1f}" stroke="{stroke}" stroke-width="1.5" stroke-dasharray="4 3"/>')
        for k, (name, example, count) in enumerate(SETTINGS):
            def sx(y):  # centre of the segment at height y (the outer edges slope)
                return (xat(k, y) + xat(k + 1, y)) / 2
            parts = name.split("|")
            for j, part in enumerate(parts):
                y = sy0 + 50 + 18 * j
                text(sx(y), y, part, 14, INK, "bold")
            y = sy0 + 54 + 18 * len(parts)
            text(sx(y), y, example, 12, MUTED)
            y += 20
            text(sx(y), y, count, 13, stroke, "bold")
        continue
    lines = examples.split("|")  # "|" splits a label over lines, for the narrow top band
    ty = mid - 4 + {1: 0, 2: 12}.get(len(lines), -10)
    text(cx, ty, title, 16, INK, "bold")
    for k, line in enumerate(lines):
        text(cx, ty + 22 + 17 * k, line, 13, MUTED)
    # the indicative number of organisations, beside the band
    nx = cx + half(mid) + 22
    a(f'<text x="{nx:.1f}" y="{mid - 2:.1f}" font-size="15" font-weight="bold" fill="{stroke}">{COUNTS[i][0]}</text>')
    a(f'<text x="{nx:.1f}" y="{mid + 16:.1f}" font-size="12" fill="{MUTED}">{COUNTS[i][1]}</text>')


a(f'<text x="{W/2}" y="{H - 14}" text-anchor="middle" font-size="11" fill="{MUTED}">'
  'Indicative numbers of organisations in England, 2026: ICSs after the April 2026 mergers (42 before); trusts and GP practices, mid 2025</text>')


def write(svg_text, name="distribution_pyramid"):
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
