"""Generate the Health Infrastructure Patterns journey diagram:

- images/infrastructure_journey.svg: the patterns as an evolution (Gall's law): each simple system that worked grew
  into the next. Trust Integration Engine, XDS, MHD and XCA, the Message/Topic Broker, the Health Information
  Exchange (federated or a Centralised Clinical Repository), the Regional Orchestration Exchange, a mesh of ROXes,
  and what comes next. Each stage says what it added and names examples from the Handbook.

Reuses the drawing helpers in data_mesh_planes.py. Run: python3 scripts/infrastructure_journey.py
"""
import math

from data_mesh_planes import Svg, write, INK, MUTED, OPS, GOV, PLAT, PIPE, EVT, DOC


def journey():
    s = Svg(1100, 760, "The health infrastructure journey: each pattern evolved from a simpler one that worked, from the Trust Integration Engine through XDS, MHD and XCA, the Message/Topic Broker, the Health Information Exchange and the Regional Orchestration Exchange, to a mesh of ROXes and what comes next")
    s.text(550, 34, "The journey: each pattern evolved from a simpler one that worked", 22, INK, bold=True)
    s.text(550, 57, "Gall's law: a complex system that works grows from a simple system that worked. Health infrastructure has grown this way.", 12, MUTED)

    def hexagon(cx, cy, r, colour, dash=False):
        pts = [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in (30, 90, 150, 210, 270, 330)]
        d = ' stroke-dasharray="7 5"' if dash else ""
        s.a('<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts) +
            f'" fill="{colour}" fill-opacity="0.07" stroke="{colour}" stroke-width="3"{d}/>')

    stages = [
        ("1", "Trust Integration", "Engine", "one connection per system,", "inside an organisation", ["every NHS Trust"], OPS),
        ("2", "IHE XDS", "", "documents shared between", "organisations", ["One London", "Lancashire and S. Cumbria", "Cheshire and Merseyside"], DOC),
        ("2", "MHD and XCA", "", "FHIR access;", "communities joined", ["YHCR", "SIDeR (Somerset)", "NRL (registry)"], DOC),
        ("2", "Message/Topic", "Broker", "notifications: a document", "exists", ["NHS England MNS"], EVT),
        ("3", "Health Information", "Exchange", "data, not only documents:", "federated, or a CCR", ["CCR: GMCR, Dorset, Essex", "federated: YHCR", "network: London"], GOV),
        ("4", "Regional Orchestration", "Exchange", "workflow between", "organisations, with events", ["NW Genomics ROX", "NPEx (pathology)"], PIPE),
        ("4", "A mesh of ROXes", "", "regions joined; each", "delivers locally", ["not yet built"], PIPE),
        ("", "Next", "", "events everywhere:", "operational data lakes", ["Chapter 17:", "data products"], PLAT),
    ]
    pos = [(140, 230), (410, 230), (680, 230), (950, 230), (950, 520), (680, 520), (410, 520), (140, 520)]
    for i, ((num, t1, t2, a1, a2, ex, col), (x, y)) in enumerate(zip(stages, pos)):
        last = i == len(stages) - 1
        hexagon(x, y, 66, col, dash=last)
        if num:
            s.text(x, y - 34, f"pattern {num}", 9, MUTED, bold=True)
        s.text(x, y - (8 if t2 else 0), t1, 12, INK, bold=True)
        if t2:
            s.text(x, y + 8, t2, 12, INK, bold=True)
        s.text(x, y + 26, "adds:", 9, col, bold=True)
        s.text(x, y + 84, a1, 10, col, bold=True)
        s.text(x, y + 97, a2, 10, col, bold=True)
        for j, e in enumerate(ex):
            s.text(x, y + 116 + j * 13, e, 10, MUTED)
    # arrows along the snake
    for (x1, y1), (x2, y2) in zip(pos, pos[1:]):
        if y1 == y2:
            d = 1 if x2 > x1 else -1
            s.arrow(x1 + d * 66, y1, x2 - d * 66, y2, MUTED, 3)
        else:
            s.arrow(x1, y1 + 150, x2, y2 - 80, MUTED, 3)

    s.a(f'<rect x="60" y="690" width="980" height="44" rx="8" fill="{GOV}" fill-opacity="0.08" stroke="{GOV}" stroke-width="1.5"/>')
    s.text(550, 708, "The infrastructure mirrors what health has done: messages inside organisations, then documents, data and workflow between them", 12, INK, bold=True)
    s.text(550, 725, "Examples are those named in the Handbook; many records combine more than one pattern", 11, MUTED)
    s.text(550, 752, "After John Gall, Systemantics (1975): Gall's law", 10, MUTED)
    return s.svg()


if __name__ == "__main__":
    write(journey(), "infrastructure_journey")
