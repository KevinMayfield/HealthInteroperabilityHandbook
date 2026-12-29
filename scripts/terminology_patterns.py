"""Generate images/terminology_patterns.svg for Chapter 24 (Terminology Patterns): the two kinds of translation.

- Local to standard, at the edge: a sender's local codes (a specimen type, an observation code, a unit spelling) get a
  SNOMED CT, LOINC or UCUM code next to them, from a small lookup table owned by the laboratory, used by the RIE's
  Message Translator (Enterprise Integration Patterns).
- Standard to national, from a terminology server: standard codes are translated to a national dataset's codes (the
  NHS England Genomics Master Dataset, MDS) with a FHIR ConceptMap and Translate Code (IHE SVCM ITI-101). One standard
  code can become more than one national field.
- Add, never replace: the local code travels with the standard one."""

INK, MUTED = "#1d2b36", "#55636e"
EDGE, CORE, NAT = "#0072ce", "#00a499", "#7c2855"
TINT = {"edge": "#eef4fb", "nat": "#f6eef3"}

o = []
a = o.append
W, H = 1000, 540
a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif">')
a('<title>Two kinds of translation: local to standard at the edge with a lookup table, standard to national with ConceptMaps</title>')
a('<defs>')
for name, colour in (("ink", INK), ("edge", EDGE), ("core", CORE), ("nat", NAT)):
    a(f'<marker id="arr-{name}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
      f'<path d="M0 0 L10 5 L0 10 z" fill="{colour}"/></marker>')
a('</defs>')
a(f'<rect width="{W}" height="{H}" fill="#fff"/>')
a(f'<text x="{W/2}" y="36" text-anchor="middle" font-size="22" font-weight="bold" fill="{INK}">Two kinds of translation</text>')
a(f'<text x="{W/2}" y="60" text-anchor="middle" font-size="13" fill="{MUTED}">Local codes become standard at the edge; standard codes become national codes where a dataset asks for them</text>')


def text(x, y, t, size=11, colour=INK, weight="normal", anchor="middle", italic=False, mono=False):
    st = ' font-style="italic"' if italic else ""
    ff = ' font-family="Menlo, Consolas, monospace"' if mono else ""
    a(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{colour}"{st}{ff}>{t}</text>')


def box(cx, cy, w, h, title, lines, colour, mono_lines=False):
    a(f'<rect x="{cx-w/2}" y="{cy-h/2}" width="{w}" height="{h}" rx="10" fill="#fff" stroke="{colour}" stroke-width="3"/>')
    y0 = cy - h / 2 + 24
    text(cx, y0, title, 14, INK, "bold")
    for i, t in enumerate(lines):
        text(cx, y0 + 20 + i * 16, t, 11, MUTED if not mono_lines else INK, mono=mono_lines)


def arrow(x1, y1, x2, y2, colour, marker, label="", above=True):
    a(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{colour}" stroke-width="3" marker-end="url(#arr-{marker})"/>')
    if label:
        text((x1 + x2) / 2, y1 - 10 if above else y1 + 20, label, 11, INK)


# zones
a(f'<rect x="20" y="84" width="440" height="380" rx="14" fill="{TINT["edge"]}"/>')
a(f'<rect x="540" y="84" width="440" height="380" rx="14" fill="{TINT["nat"]}"/>')
text(240, 110, "Local to standard: at the edge", 15, EDGE, "bold")
text(760, 110, "Standard to national: Concept Maps", 15, NAT, "bold")
text(240, 130, "Patterns 1 and 2: Lookup Table, Value Set", 12, MUTED)
text(760, 130, "Patterns 3 to 5: Concept Map and Terminology Services", 12, MUTED)

CY, BH = 222, 118
box(120, CY, 170, BH, "Sender", ["local codes, e.g.", "FFPET  specimen", "TCC  tumour cells", "% (IS)  unit"], INK)
box(340, CY, 180, BH, "Lookup Table", ["in the integration", "engine, owned by", "the laboratory: local to", "SNOMED CT, LOINC, UCUM"], EDGE)
box(500, CY + 150, 190, 92, "The message", ["standard code first,", "local code alongside"], CORE)
box(660, CY, 180, BH, "Concept Map", ["exchanged as a file,", "offered by a Terminology", "Service (ITI-101), checked", "on an external one (ITI-99)"], NAT)
box(880, CY, 170, BH, "National dataset", ["e.g. MDS", "PS-011  TUMOUR", "PS-012  FFPE", "(from one SNOMED code)"], INK)

arrow(205 + 4, CY, 250 - 4, CY, EDGE, "edge")
# lookup table -> message -> ConceptMap
a(f'<path d="M340 {CY+BH/2+4} L340 {CY+150} L{500-95-4} {CY+150}" fill="none" stroke="{EDGE}" stroke-width="3" marker-end="url(#arr-edge)"/>')
a(f'<path d="M{500+95+4} {CY+150} L660 {CY+150} L660 {CY+BH/2+6}" fill="none" stroke="{NAT}" stroke-width="3" marker-end="url(#arr-nat)"/>')
arrow(750 + 4, CY, 795 - 4, CY, NAT, "nat")

# characteristics
for i, t in enumerate(("small, one to one, changes with the", "sender's system: a Lookup Table is enough")):
    text(240, 422 + i * 16, t, 11, MUTED, italic=True)
for i, t in enumerate(("shared, versioned, can be one to many:", "a Concept Map, held once, used by many")):
    text(760, 422 + i * 16, t, 11, MUTED, italic=True)

text(W / 2, H - 46, "Add, never replace: the local code, value and unit always travel with the standard code.", 13, CORE, "bold")
text(W / 2, H - 24, "Units are coded in UCUM at the edge; values are never converted.",
     12, MUTED, italic=True)


def write(svg_text, name="terminology_patterns"):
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
