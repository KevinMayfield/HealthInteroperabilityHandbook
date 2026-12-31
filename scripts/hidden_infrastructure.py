"""Generate the Health Infrastructure Patterns diagram of the hidden infrastructure:

- images/hidden_infrastructure.svg: an iceberg. Above the waterline, what managers, projects and books describe:
  the shared care record's name, its supplier and its viewer. Below, the infrastructure that makes it work and is
  rarely written down: HIEs, XDS registries and repositories, XCA gateways, FHIR APIs, Master Patient Indexes,
  Trust Integration Engines, document and event feeds, and brokers. Generic: true of most regions.

Reuses the drawing helpers in data_mesh_planes.py. Run: python3 scripts/hidden_infrastructure.py
"""
from data_mesh_planes import Svg, write, INK, MUTED, OPS, GOV, PLAT, PIPE, EVT, DOC, CMD


def iceberg():
    s = Svg(1000, 720, "The hidden infrastructure of the NHS, as an iceberg: above the waterline, the shared care record's name, supplier and viewer, which is what gets described; below it, the HIEs, XDS registries and repositories, XCA gateways, FHIR APIs, Master Patient Indexes, Trust Integration Engines, feeds and brokers that make it work and are rarely written down")
    s.text(500, 34, "The hidden infrastructure: the tip is what gets named", 22, INK, bold=True)
    s.text(500, 57, "Most people can name the integration engine and XDS. The patterns that make them work together sit below the waterline.", 12, MUTED)

    sea = "#1f6fb2"
    water_y = 250
    # sky and sea
    s.a(f'<rect x="20" y="{water_y}" width="960" height="400" fill="{sea}" fill-opacity="0.08"/>')
    s.a(f'<line x1="20" y1="{water_y}" x2="980" y2="{water_y}" stroke="{sea}" stroke-width="2.5" stroke-dasharray="10 6"/>')
    s.text(970, water_y - 8, "what is described", 11, sea, "end", True)
    s.text(970, water_y + 20, "what is built and run", 11, sea, "end", True)
    # iceberg: small tip, large body
    tip = "500,84 592,132 630,190 660,250 340,250 372,185 408,132"
    body = "340,250 660,250 775,290 815,360 855,450 800,560 640,630 360,630 200,560 145,450 185,360 225,290"
    s.a(f'<polygon points="{tip}" fill="#fff" stroke="{GOV}" stroke-width="3"/>')
    s.a(f'<polygon points="{body}" fill="#fff" fill-opacity="0.9" stroke="{GOV}" stroke-width="3" stroke-dasharray="8 5"/>')

    # above the waterline: the infrastructure people already name
    s.text(500, 150, "Infrastructure people name", 12, INK, bold=True)
    s.chip(500, 172, "Trust Integration Engine", OPS)
    s.chip(500, 198, "IHE XDS", DOC)
    s.text(500, 220, "and the shared care record", 10, MUTED)
    s.text(500, 238, "in strategies, business cases and books", 10, GOV, bold=True)

    # below the waterline: the infrastructure patterns, then what joins them
    s.text(500, 280, "the infrastructure patterns", 11, GOV, bold=True)
    rows = [
        (310, [("Trust Integration Engine (Message Broker)", OPS), ("Enterprise Document Sharing", DOC)]),
        (355, [("Cross-Community Document Sharing", DOC), ("Topics Broker (Pub/Sub)", EVT)]),
        (400, [("Health Information Exchange: federated, or a Centralised Clinical Repository", PLAT)]),
        (445, [("Master Patient Index", EVT), ("Regional Orchestration Exchange", PIPE), ("a mesh of ROXes", PIPE)]),
        (500, [("FHIR APIs (MHD, IPA, supplier)", DOC), ("MDM_T02, ADT and PIX feeds", EVT), ("orders and results", CMD)]),
        (545, [("links between regions", DOC), ("data sharing agreements", GOV)]),
    ]
    for y, chips in rows:
        widths = [10 + 6.4 * len(t) for t, _ in chips]
        gap = 18
        total = sum(widths) + gap * (len(chips) - 1)
        x = 500 - total / 2
        for (t, col), w in zip(chips, widths):
            s.chip(x + w / 2, y, t, col)
            x += w + gap
    s.text(500, 475, "and what joins them", 10, GOV, bold=True)
    s.text(500, 592, "shared, long-lived and critical; rarely in the description", 11, GOV, bold=True)
    s.text(500, 610, "so each new project risks building it again", 11, MUTED)

    # side notes
    s.text(130, 120, "Described", 13, INK, bold=True)
    s.text(130, 140, "a product, an integration", 10, MUTED)
    s.text(130, 154, "engine, perhaps one", 10, MUTED)
    s.text(130, 168, "standard such as XDS", 10, MUTED)
    s.text(870, 120, "Also there", 13, INK, bold=True)
    s.text(870, 140, "several patterns, side by", 10, MUTED)
    s.text(870, 154, "side, each added when it", 10, MUTED)
    s.text(870, 168, "was needed", 10, MUTED)

    s.a(f'<rect x="40" y="664" width="920" height="30" rx="8" fill="{GOV}" fill-opacity="0.08" stroke="{GOV}" stroke-width="1.5"/>')
    s.text(500, 684, "Naming the infrastructure in patterns is the first step to seeing what already exists, and what can be reused or joined", 12, INK, bold=True)
    return s.svg()


if __name__ == "__main__":
    write(iceberg(), "hidden_infrastructure")
