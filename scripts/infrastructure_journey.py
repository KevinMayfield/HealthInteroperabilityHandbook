"""Generate the Health Infrastructure Patterns journey diagram:

- images/infrastructure_journey.svg: the patterns as a graph over time (Gall's law): each pattern grew from one or
  more simpler patterns that worked. Columns are eras, from HL7 v2 Trust Integration Engines to IHE XDS, then FHIR,
  then regional workflow and events. Arrows show which pattern each grew from: the ROX from the TIE and the broker;
  the Topics Broker (Pub/Sub) from the TIE and/or XDS; a Centralised Clinical Repository from XDS; a federated HIE from
  XCA and MHD; and so on.

Reuses the drawing helpers in data_mesh_planes.py. Run: python3 scripts/infrastructure_journey.py
"""
from data_mesh_planes import Svg, write, INK, MUTED, OPS, GOV, PLAT, PIPE, EVT, DOC


def journey():
    s = Svg(1100, 700, "The health infrastructure journey as a graph over time: the Trust Integration Engine first, then IHE XDS and XCA, then MHD, the Topics Broker (Pub/Sub), the federated HIE and the Centralised Clinical Repository, then the Regional Orchestration Exchange and a mesh of ROXes, and next, events everywhere; arrows show which patterns each grew from")
    s.text(550, 34, "The journey: each pattern grew from simpler ones that worked", 22, INK, bold=True)
    s.text(550, 57, "Gall's law: a complex system that works grows from a simple system that worked. Arrows show what each pattern grew from.", 12, MUTED)

    eras = [("1990s", "HL7 v2 messages", 110), ("2000s", "IHE documents", 330), ("2010s", "FHIR and data", 550),
            ("2020s", "regional workflow, events", 770), ("next", "", 990)]
    for i, (era, sub, x) in enumerate(eras):
        s.a(f'<rect x="{x - 105}" y="80" width="210" height="520" rx="10" fill="{GOV if i % 2 else PLAT}" fill-opacity="0.05"/>')
        s.text(x, 102, era, 14, INK, bold=True)
        if sub:
            s.text(x, 119, sub, 10, MUTED)

    w, h = 170, 56
    nodes = {
        "TIE": (110, 330, "Trust Integration Engine", "Message Broker; Chapter 11", OPS),
        "XDS": (330, 230, "Enterprise|Document Sharing", "IHE XDS; Chapter 17", DOC),
        "XCA": (330, 450, "Cross-Community|Document Sharing", "IHE XCA; Chapter 17", DOC),
        "MHD": (550, 175, "MHD: the same, in FHIR", "Chapter 17", DOC),
        "BRK": (550, 280, "Topics Broker", "Pub/Sub; Chapter 11", EVT),
        "CCR": (550, 385, "Centralised|Clinical Repository", "Chapter 17", GOV),
        "FED": (550, 500, "Federated HIE", "Chapter 17", GOV),
        "ROX": (770, 300, "Regional|Orchestration Exchange", "Chapter 11", PIPE),
        "MESH": (770, 440, "A mesh of ROXes", "Chapter 11", PIPE),
        "NEXT": (990, 360, "Events everywhere", "operational data lakes", PLAT),
    }
    # (from, to, label, label x, label y)
    edges = [("TIE", "XDS", "MDM_T02 feed", 168, 262), ("TIE", "BRK", "", 0, 0), ("XDS", "BRK", "DSUB", 452, 246),
             ("XDS", "MHD", "", 0, 0), ("XDS", "XCA", "", 0, 0), ("XDS", "CCR", "", 0, 0),
             ("XCA", "FED", "Scatter-Gather", 418, 500), ("BRK", "ROX", "topics", 667, 276),
             ("ROX", "MESH", "", 0, 0), ("ROX", "NEXT", "", 0, 0), ("CCR", "NEXT", "", 0, 0)]

    def anchor(n, other):
        x, y = nodes[n][:2]
        ox, oy = nodes[other][:2]
        if abs(ox - x) < 20:
            return (x, y + (h / 2 if oy > y else -h / 2))
        return (x + (w / 2 if ox > x else -w / 2), y)

    for a, b, label, lx, ly in edges:
        x1, y1 = anchor(a, b)
        x2, y2 = anchor(b, a)
        s.arrow(x1, y1, x2, y2, MUTED, 2)
        if label:
            s.text(lx, ly, label, 9, MUTED, bold=True)

    # MHD and IPA APIs feed the federated HIE: routed down the right of the 2010s column
    mx, my = nodes["MHD"][:2]
    fx, fy = nodes["FED"][:2]
    s.a(f'<polyline points="{mx + w / 2},{my} {mx + w / 2 + 12},{my} {mx + w / 2 + 12},{fy}" fill="none" stroke="{MUTED}" stroke-width="2"/>')
    s.arrow(mx + w / 2 + 12, fy, fx + w / 2, fy, MUTED, 2)
    s.text(mx + w / 2 + 16, fy - 12, "FHIR APIs", 9, MUTED, "start", True)

    # the TIE grows into the ROX: routed over the top of the 2000s and 2010s
    tx, ty = nodes["TIE"][:2]
    rx, ry = nodes["ROX"][:2]
    s.a(f'<polyline points="{tx},{ty - h / 2} {tx},134 {rx},134" fill="none" stroke="{OPS}" stroke-width="2.5" stroke-dasharray="7 4"/>')
    s.arrow(rx, 134, rx, ry - h / 2, OPS, 2.5, dash=True)
    s.text(440, 128, "the TIE grows into the ROX", 10, OPS, bold=True)

    for k, (x, y, title, sub, col) in nodes.items():
        dash = ' stroke-dasharray="7 5"' if k == "NEXT" else ""
        s.a(f'<rect x="{x - w / 2}" y="{y - h / 2}" width="{w}" height="{h}" rx="10" fill="#fff" stroke="{col}" stroke-width="2.5"{dash}/>')
        if "|" in title:
            t1, t2 = title.split("|")
            s.text(x, y - 9, t1, 11, INK, bold=True)
            s.text(x, y + 5, t2, 11, INK, bold=True)
            s.text(x, y + 19, sub, 9, col, bold=True)
        else:
            s.text(x, y - 3, title, 11, INK, bold=True)
            s.text(x, y + 13, sub, 9, col, bold=True)

    s.a(f'<rect x="60" y="620" width="980" height="44" rx="8" fill="{GOV}" fill-opacity="0.08" stroke="{GOV}" stroke-width="1.5"/>')
    s.text(550, 638, "Nothing is replaced: each region adds the next pattern alongside the ones that already work", 12, INK, bold=True)
    s.text(550, 655, "Messages inside organisations first, then documents, data, workflow and events between them: what health itself has done", 11, MUTED)
    s.text(550, 688, "After John Gall, Systemantics (1975): Gall's law. Eras are approximate.", 10, MUTED)
    return s.svg()


if __name__ == "__main__":
    write(journey(), "infrastructure_journey")
