"""Generate two handbook diagrams for chapter 13:

- images/trains_into_the_yard.svg: message trains arrive at the Regional Orchestration Exchange FHIR Server, which sends
  each train on and unloads its wagons into the Regional Genomic Data Repository (the yard).
- images/queries_on_the_wagons.svg: internal systems (Data Engineering, the ROX) query the repository directly;
  the two external APIs, the Regional Genomic Document API and the future Regional
  Genomic Data API, are drawn from the repository, and systems query the wagons through them.
"""

INK, MUTED, FAINT = "#1d2b36", "#55636e", "#8a8f94"
WAGON_FILL, WAGON_EDGE, SLEEPER = "#f3e9ee", "#7c2855", "#c9a3b6"
FHIR, V2, DOC, YARD, QUERY = "#0072ce", "#ed8b00", "#00a499", "#ed8b00", "#330072"
FUT = "0.55"
W = 960
o = []


def a(s):
    o.append(s)


def start(h, title, heading, sub):
    o.clear()
    a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" font-family="Helvetica, Arial, sans-serif">')
    a(f'<title>{title}</title>')
    a(f'<rect width="{W}" height="{h}" fill="#fff"/>')
    a(f'<text x="480" y="36" text-anchor="middle" font-size="22" font-weight="bold" fill="{INK}">{heading}</text>')
    a(f'<text x="480" y="60" text-anchor="middle" font-size="13" fill="{MUTED}">{sub}</text>')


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
    y = ybase - 70
    a(f'<rect x="{x}" y="{y}" width="{w}" height="52" rx="4" fill="{WAGON_FILL}" stroke="{WAGON_EDGE}" stroke-width="2.5"/>')
    a(f'<text x="{x + w / 2}" y="{y + 23}" text-anchor="middle" font-size="12" font-weight="bold" fill="{INK}">{title}</text>')
    a(f'<text x="{x + w / 2}" y="{y + 40}" text-anchor="middle" font-size="10" fill="{MUTED}">{sub}</text>')
    wheels(x, w, ybase)
    return x + w


def pdf_container(x, ybase, w=76):
    y = ybase - 74
    a(f'<rect x="{x}" y="{y}" width="{w}" height="56" rx="3" fill="#6b747c" stroke="{INK}" stroke-width="2"/>')
    for dx in range(12, w, 14):
        a(f'<line x1="{x + dx}" y1="{y + 4}" x2="{x + dx}" y2="{y + 52}" stroke="#58616a" stroke-width="2"/>')
    a(f'<rect x="{x + 14}" y="{y + 14}" width="48" height="24" rx="3" fill="#c8102e"/>')
    a(f'<text x="{x + 38}" y="{y + 31}" text-anchor="middle" font-size="13" font-weight="bold" fill="#fff">PDF</text>')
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
        x = {"wagon": wagon, "pdf": pdf_container, "loco": loco}[kind](x, ybase, *args)
        if i < len(parts) - 1:
            coupling(x, ybase)
            x += 6
    return x


def arrow(x1, y1, x2, y2, colour=INK, label=None, lx=None, ly=None, anchor="middle"):
    a(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{colour}" stroke-width="3"/>')
    if x1 == x2:  # vertical
        d = 1 if y2 > y1 else -1
        a(f'<path d="M{x2 - 7} {y2 - 10 * d} L{x2} {y2} L{x2 + 7} {y2 - 10 * d} z" fill="{colour}"/>')
    else:
        d = 1 if x2 > x1 else -1
        a(f'<path d="M{x2 - 10 * d} {y2 - 7} L{x2} {y2} L{x2 - 10 * d} {y2 + 7} z" fill="{colour}"/>')
    if label:
        a(f'<text x="{lx}" y="{ly}" text-anchor="{anchor}" font-size="11" fill="{MUTED}">{label}</text>')


def gate(x, y, w, h, colour, fill, tag, title, lines):
    """An external interface: a gate in the yard fence."""
    a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}" stroke="{colour}" stroke-width="3"/>')
    a(f'<rect x="{x + 14}" y="{y - 11}" width="{len(tag) * 7 + 16}" height="22" rx="11" fill="{colour}"/>')
    a(f'<text x="{x + 22}" y="{y + 4}" font-size="11" font-weight="bold" fill="#fff">{tag}</text>')
    for i, t in enumerate(title):
        a(f'<text x="{x + w / 2}" y="{y + 32 + i * 18}" text-anchor="middle" font-size="15" font-weight="bold" fill="{INK}">{t}</text>')
    ty = y + 40 + len(title) * 18
    for i, t in enumerate(lines):
        a(f'<text x="{x + 20}" y="{ty + i * 18}" font-size="12" fill="{INK}">•</text>')
        a(f'<text x="{x + 30}" y="{ty + i * 18}" font-size="12" fill="{INK}">{t}</text>')



def magnifier(cx, cy, colour=QUERY):
    a(f'<circle cx="{cx}" cy="{cy}" r="13" fill="#fff" stroke="{colour}" stroke-width="4"/>')
    a(f'<line x1="{cx + 9}" y1="{cy + 9}" x2="{cx + 22}" y2="{cy + 22}" stroke="{colour}" stroke-width="6" stroke-linecap="round"/>')


def query(x1, y1, x2, y2, label, lx, ly, anchor="middle"):
    """A query: dashed line with an arrow head at the wagons it looks at."""
    a(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{QUERY}" stroke-width="2.5" stroke-dasharray="7 5"/>')
    import math
    ang = math.atan2(y2 - y1, x2 - x1)
    p = [(x2, y2), (x2 - 11 * math.cos(ang) + 6 * math.sin(ang), y2 - 11 * math.sin(ang) - 6 * math.cos(ang)),
         (x2 - 11 * math.cos(ang) - 6 * math.sin(ang), y2 - 11 * math.sin(ang) + 6 * math.cos(ang))]
    a(f'<path d="M{p[0][0]:.1f} {p[0][1]:.1f} L{p[1][0]:.1f} {p[1][1]:.1f} L{p[2][0]:.1f} {p[2][1]:.1f} z" fill="{QUERY}"/>')
    a(f'<text x="{lx}" y="{ly}" text-anchor="{anchor}" font-size="11" font-weight="bold" fill="{QUERY}">{label}</text>')


def yard(x, y, w, h, colour, fill, tag, title, sub):
    a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{fill}" stroke="{colour}" stroke-width="3" stroke-dasharray="10 6"/>')
    a(f'<rect x="{x + 14}" y="{y - 11}" width="{len(tag) * 7 + 16}" height="22" rx="11" fill="{colour}"/>')
    a(f'<text x="{x + 22}" y="{y + 4}" font-size="11" font-weight="bold" fill="#fff">{tag}</text>')
    a(f'<text x="{x + 22}" y="{y + 36}" font-size="16" font-weight="bold" fill="{INK}">{title}</text>')
    a(f'<text x="{x + 22}" y="{y + 55}" font-size="12" fill="{MUTED}">{sub}</text>')


def party(x, y, w, h, lines, sub):
    a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="#eef1f4" stroke="{INK}" stroke-width="2"/>')
    for i, t in enumerate(lines):
        a(f'<text x="{x + w / 2}" y="{y + 28 + i * 17}" text-anchor="middle" font-size="13" font-weight="bold" fill="{INK}">{t}</text>')
    a(f'<text x="{x + w / 2}" y="{y + 32 + len(lines) * 17}" text-anchor="middle" font-size="11" fill="{MUTED}">{sub}</text>')
    magnifier(x + w - 22, y + h - 24)


def repository(YX, YY, YW, YH):
    yard(YX, YY, YW, YH, YARD, "#fff4e5", "YARD: internal", "Regional Genomic Data Repository",
         "Every wagon from every train, sorted into sidings by patient, order and specimen")
    for ybase, label, parts in [
            (YY + 140, "Patient A", [("wagon", "Patient", "NHS Number"), ("wagon", "Order", "test, requester"),
                                     ("wagon", "Specimen", "accession"), ("wagon", "Results", "analyser")]),
            (YY + 240, "Patient B", [("wagon", "Patient", "NHS Number"), ("wagon", "Order", "test, requester"),
                                     ("wagon", "Variants", "analysis"), ("wagon", "Report", "PDF")])]:
        track(YX + 110, YX + 470, ybase, colour=YARD)
        a(f'<text x="{YX + 24}" y="{ybase - 24}" font-size="12" font-weight="bold" fill="{INK}">{label}</text>')
        train(YX + 120, ybase, parts)


def inventory(iy, cards):
    a(f'<text x="480" y="{iy - 2}" text-anchor="middle" font-size="12" font-weight="bold" fill="{MUTED}">'
      'Each has an inventory (a CapabilityStatement)</text>')
    w = (900 - 12 * (len(cards) - 1)) / len(cards)
    for i, (colour, text, cid, op) in enumerate(cards):
        cx = 30 + i * (w + 12)
        a(f'<g opacity="{op}">')
        a(f'<rect x="{cx}" y="{iy + 10}" width="{w}" height="44" rx="8" fill="#fff" stroke="{colour}" stroke-width="2.5"/>')
        a(f'<text x="{cx + w / 2}" y="{iy + 29}" text-anchor="middle" font-size="12" font-weight="bold" fill="{INK}">{text}</text>')
        a(f'<text x="{cx + w / 2}" y="{iy + 45}" text-anchor="middle" font-size="10" fill="{MUTED}">{cid}</text>')
        a('</g>')


def write(name):
    """Write images/<name>.svg and, if rsvg-convert is installed, a 1600px wide PNG beside it."""
    import os, shutil, subprocess
    o.append('</svg>')
    images = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "images")
    svg = os.path.join(images, name + ".svg")
    with open(svg, "w") as f:
        f.write("\n".join(o))
    print("wrote", svg)
    if shutil.which("rsvg-convert"):
        png = os.path.join(images, name + ".png")
        subprocess.run(["rsvg-convert", "-w", "1600", svg, "-o", png], check=True)
        print("wrote", png)
    else:
        print("rsvg-convert not found: PNG not regenerated")


def trains_into_the_yard():
    start(720, "Trains into the yard: message trains arrive at the Regional Orchestration Exchange FHIR Server, which sends "
          "each train on and unloads its wagons into the Regional Genomic Data Repository, sorted by patient, order and specimen",
          "Trains into the yard",
          "Every train is sent on as before, and a copy of each of its wagons is unloaded into the yard")
    a(f'<text x="40" y="96" font-size="13" font-weight="bold" fill="{MUTED}">Trains in: messages from hospitals and laboratories</text>')
    a(f'<line x1="30" y1="112" x2="290" y2="112" stroke="{INK}" stroke-width="2"/>')
    track(30, 330, 186)
    train(40, 186, [("wagon", "Patient", "NHS Number"), ("wagon", "Order", "test, requester"),
                    ("loco", FHIR, "Message", "FHIR", 96, "electric")])
    track(30, 330, 286)
    train(40, 286, [("wagon", "Patient", "NHS Number"), ("wagon", "Report", "PDF, results"),
                    ("loco", V2, "Message", "HL7 v2", 96, "diesel")])
    arrow(336, 160, 366, 160)
    arrow(336, 260, 366, 260)
    GX, GY, GW, GH = 376, 120, 300, 150
    gate(GX, GY, GW, GH, FHIR, "#eaf2fb", "WAY IN: external",
         ["Regional Orchestration Exchange", "FHIR Server"],
         ["Receives each train", "Unloads its wagons into the yard", "Sends the train on"])
    arrow(GX + GW + 6, 208, 760, 208, label="carries on", lx=GX + GW + 47, ly=230)
    a(f'<rect x="770" y="160" width="160" height="96" rx="6" fill="#eef1f4" stroke="{INK}" stroke-width="2"/>')
    a(f'<text x="850" y="196" text-anchor="middle" font-size="13" font-weight="bold" fill="{INK}">Laboratories</text>')
    a(f'<text x="850" y="214" text-anchor="middle" font-size="13" font-weight="bold" fill="{INK}">and hospitals</text>')
    a(f'<text x="850" y="236" text-anchor="middle" font-size="11" fill="{MUTED}">the order or report</text>')
    a(f'<text x="850" y="250" text-anchor="middle" font-size="11" fill="{MUTED}">arrives as before</text>')
    arrow(GX + GW / 2, GY + GH + 4, GX + GW / 2, 326, colour=FHIR)
    a(f'<text x="{GX + GW / 2 + 12}" y="{GY + GH + 30}" font-size="11" fill="{MUTED}">wagons unloaded</text>')
    YX, YY, YW, YH = 30, 330, 900, 270
    repository(YX, YY, YW, YH)
    # how the wagons are sorted
    NX = 640
    a(f'<rect x="{NX}" y="{YY + 86}" width="270" height="150" rx="8" fill="#fff" stroke="{YARD}" stroke-width="2"/>')
    a(f'<text x="{NX + 135}" y="{YY + 112}" text-anchor="middle" font-size="13" font-weight="bold" fill="{INK}">Sorted by their labels</text>')
    for i, t in enumerate(["Patient: NHS Number", "Order: order number", "Specimen: accession number",
                           "Wagons from different trains, days", "apart, land in the same siding"]):
        bullet = i < 3
        a(f'<text x="{NX + 18}" y="{YY + 138 + i * 19}" font-size="12" fill="{INK}">{"•" if bullet else ""}</text>')
        a(f'<text x="{NX + 30 if bullet else NX + 18}" y="{YY + 138 + i * 19}" font-size="12" fill="{INK if bullet else MUTED}">{t}</text>')
    inventory(640, [(FHIR, "Way in: the trains it accepts", "RegionalIntegrationEngine", "1"),
                    (YARD, "Repository: the wagons it holds", "RegionalGenomicDataRepository", "1")])
    write("trains_into_the_yard")


def queries_on_the_wagons():
    OFF = -230  # the layout below was drawn with the repository at y=330
    start(985, "Queries on the wagons: Data Engineering and the ROX query the Regional Genomic Data Repository directly; the "
          "Regional Genomic Document API and the future Regional Genomic Data API are drawn from it; clinical systems, shared care records and portals find and "
          "fetch documents (ITI-67, ITI-68), signposted by the National Record Locator; in future, systems outside the "
          "network query the wagons themselves",
          "Queries on the wagons",
          "Internal systems query the yard directly; everyone else queries its wagons through two external APIs")
    YX, YY, YW, YH = 30, 330 + OFF, 600, 270
    repository(YX, YY, YW, YH)
    # internal queries: straight onto the yard's wagons
    WAG_END = YX + 120 + 4 * 82 - 6
    party(700, 380 + OFF, 230, 120, ["Data Engineering", "and the ROX"], "internal: query the yard directly")
    query(696, 412 + OFF, WAG_END + 6, YY + 140 - 44, "work waiting", 690, 404 + OFF, anchor="end")
    query(696, 470 + OFF, WAG_END + 6, YY + 240 - 44, "results for this order", 690, 462 + OFF, anchor="end")
    # Document API
    DX, DY, DW, DH = 60, 650 + OFF, 570, 200
    yard(DX, DY, DW, DH, DOC, "#e6f6f5", "YARD: external", "Regional Genomic Document API",
         "A view of the repository for documents: each report as metadata and the signed PDF")
    arrow(330, YY + YH + 4, 330, DY - 4, colour=DOC)
    a(f'<text x="342" y="{YY + YH + 30}" font-size="11" fill="{MUTED}">drawn from the repository (a facade)</text>')
    ends = []
    for i, label in enumerate(["Patient A", "Patient B"]):
        xb = DX + 14 + i * 260
        ybase = DY + 170
        track(xb, xb + 240, ybase, colour=DOC)
        a(f'<text x="{xb}" y="{ybase - 82}" font-size="12" font-weight="bold" fill="{INK}">{label}</text>')
        x0 = xb + 30
        ends.append((x0, train(x0, ybase, [("wagon", "Metadata", "DocumentReference", 110), ("pdf",)])))
    party(700, 690 + OFF, 230, 120, ["Clinical systems,", "shared care records,", "portals"], "anyone caring for the patient")
    mx, px = ends[1]
    query(696, 716 + OFF, mx + 55, DY + 170 - 72, "ITI-67 find documents", 690, 706 + OFF, anchor="end")
    query(696, 776 + OFF, px + 6, DY + 170 - 46, "ITI-68 fetch a document", 690, 766 + OFF, anchor="end")
    y0 = 818 + OFF
    a(f'<line x1="770" y1="{y0 + 28}" x2="770" y2="{y0 + 56}" stroke="{INK}" stroke-width="3"/>')
    a(f'<path d="M700 {y0} L828 {y0} L844 {y0 + 14} L828 {y0 + 28} L700 {y0 + 28} z" fill="{INK}"/>')
    a(f'<text x="766" y="{y0 + 19}" text-anchor="middle" font-size="11" font-weight="bold" fill="#fff">National Record Locator</text>')
    a(f'<text x="784" y="{y0 + 46}" font-size="11" fill="{MUTED}">signposts to the Document API</text>')
    # Data API (future)
    AX, AY, AW, AH = 60, 912 + OFF, 570, 200
    a(f'<line x1="42" y1="{YY + YH + 4}" x2="42" y2="{AY + 60}" stroke="{DOC}" stroke-width="3" stroke-dasharray="3 6" opacity="{FUT}"/>')
    arrow(42, AY + 60, AX - 4, AY + 60, colour=DOC)
    a(f'<g opacity="{FUT}">')
    yard(AX, AY, AW, AH, DOC, "#f4fbfa", "YARD: external, future", "Regional Genomic Data API",
         "Future: a view of the repository's wagons, following the EU Health Data API")
    ybase = AY + 170
    track(AX + 24, AX + 520, ybase, colour=DOC)
    a(f'<text x="{AX + 24}" y="{ybase - 82}" font-size="12" font-weight="bold" fill="{INK}">Patient A</text>')
    dend = train(AX + 54, ybase, [("wagon", "Patient", "NHS Number"), ("wagon", "Results", "analyser"),
                                   ("wagon", "Variants", "analysis"), ("wagon", "Order", "in progress")])
    party(700, 952 + OFF, 230, 120, ["Systems outside", "the network"], "future")
    query(696, 980 + OFF, dend + 6, ybase - 44, "results and variants", 690, 970 + OFF, anchor="end")
    query(696, 1040 + OFF, dend + 6, ybase - 24, "orders in progress", 690, 1030 + OFF, anchor="end")
    a('</g>')
    inventory(1150 + OFF, [(YARD, "Repository: the wagons it holds", "RegionalGenomicDataRepository", "1"),
                           (DOC, "Document API: the documents", "RegionalGenomicDocumentAPI", "1"),
                           (DOC, "Data API (future)", "HealthDataAPI", FUT)])
    write("queries_on_the_wagons")


if __name__ == "__main__":
    trains_into_the_yard()
    queries_on_the_wagons()
