"""Generate the Health Infrastructure Patterns diagram of the hidden infrastructure:

- images/hidden_infrastructure.svg: an iceberg. Above the waterline, what managers, projects and books describe:
  the shared care record's name, its supplier and its viewer. Below, the infrastructure that makes it work and is
  rarely written down: HIEs, XDS registries and repositories, XCA gateways, FHIR APIs, Master Patient Indexes,
  Trust Integration Engines, document and event feeds, and brokers. London and Cheshire and Merseyside as examples.

Reuses the drawing helpers in data_mesh_planes.py. Run: python3 scripts/hidden_infrastructure.py
"""
from data_mesh_planes import Svg, write, INK, MUTED, OPS, GOV, PLAT, PIPE, EVT, DOC, CMD


def iceberg():
    s = Svg(1000, 720, "The hidden infrastructure of the NHS, as an iceberg: above the waterline, the shared care record's name, supplier and viewer, which is what gets described; below it, the HIEs, XDS registries and repositories, XCA gateways, FHIR APIs, Master Patient Indexes, Trust Integration Engines, feeds and brokers that make it work and are rarely written down")
    s.text(500, 34, "The hidden infrastructure: projects describe products", 22, INK, bold=True)
    s.text(500, 57, "What is announced is the record and its supplier. What makes it work sits below the waterline, and is rarely written down.", 12, MUTED)

    sea = "#1f6fb2"
    water_y = 250
    # sky and sea
    s.a(f'<rect x="20" y="{water_y}" width="960" height="400" fill="{sea}" fill-opacity="0.08"/>')
    s.a(f'<line x1="20" y1="{water_y}" x2="980" y2="{water_y}" stroke="{sea}" stroke-width="2.5" stroke-dasharray="10 6"/>')
    s.text(970, water_y - 8, "what is described", 11, sea, "end", True)
    s.text(970, water_y + 20, "what is built and run", 11, sea, "end", True)
    # iceberg: small tip, large body
    tip = "500,96 600,180 640,250 360,250 410,170"
    body = "360,250 640,250 760,330 850,450 800,560 640,630 360,630 200,560 150,450 240,330"
    s.a(f'<polygon points="{tip}" fill="#fff" stroke="{GOV}" stroke-width="3"/>')
    s.a(f'<polygon points="{body}" fill="#fff" fill-opacity="0.9" stroke="{GOV}" stroke-width="3" stroke-dasharray="8 5"/>')

    # above the waterline
    s.text(500, 160, "London Care Record", 13, INK, bold=True)
    s.text(500, 178, "Share2Care", 13, INK, bold=True)
    s.text(500, 200, "the record's name, the supplier,", 10, MUTED)
    s.text(500, 214, "the viewer clinicians open", 10, MUTED)
    s.text(500, 236, "in strategies, business cases and books", 10, GOV, bold=True)

    # below the waterline: patterns as chips, grouped in rows
    rows = [
        (300, [("Cerner HIEs, local and central", PLAT), ("IHE XDS registry and repository", DOC)]),
        (360, [("XCA gateways", DOC), ("FHIR APIs (MHD, IPA, Cerner)", DOC), ("Master Patient Index", EVT)]),
        (420, [("Graphnet repository", PLAT), ("Trust Integration Engines", OPS), ("Message/Topic Broker", PIPE)]),
        (480, [("MDM_T02 and ITI-41 feeds", EVT), ("ADT and PIX feeds", EVT), ("orders and results", CMD)]),
        (540, [("links between regions (XDS to XDS)", DOC), ("data sharing agreements", GOV)]),
    ]
    for y, chips in rows:
        widths = [10 + 6.4 * len(t) for t, _ in chips]
        gap = 18
        total = sum(widths) + gap * (len(chips) - 1)
        x = 500 - total / 2
        for (t, col), w in zip(chips, widths):
            s.chip(x + w / 2, y, t, col)
            x += w + gap
    s.text(500, 592, "shared, long-lived and critical; rarely in the description", 11, GOV, bold=True)
    s.text(500, 610, "so each new project risks building it again", 11, MUTED)

    # side notes
    s.text(130, 120, "Described", 13, INK, bold=True)
    s.text(130, 140, "One London as IHE XDS", 10, MUTED)
    s.text(130, 154, "Cheshire and Merseyside", 10, MUTED)
    s.text(130, 168, "as Graphnet", 10, MUTED)
    s.text(870, 120, "Also there", 13, INK, bold=True)
    s.text(870, 140, "Cerner HIEs (FHIR APIs)", 10, MUTED)
    s.text(870, 154, "Share2Care XDS, linked", 10, MUTED)
    s.text(870, 168, "to Lancashire and S. Cumbria", 10, MUTED)

    s.a(f'<rect x="40" y="664" width="920" height="30" rx="8" fill="{GOV}" fill-opacity="0.08" stroke="{GOV}" stroke-width="1.5"/>')
    s.text(500, 684, "Naming the infrastructure in patterns is the first step to seeing what already exists, and what can be reused or joined", 12, INK, bold=True)
    s.text(500, 712, "Examples from the London and Cheshire and Merseyside shared care records", 10, MUTED)
    return s.svg()


if __name__ == "__main__":
    write(iceberg(), "hidden_infrastructure")
