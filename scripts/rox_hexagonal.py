"""Generate the Health Infrastructure Patterns diagram for the Regional Orchestration Exchange (ROX):

- images/rox_hexagonal.svg: the ROX as a hexagonal architecture, an evolution of the Trust Integration Engine and
  the Topics Broker (Pub/Sub). Inputs: ADT and PIX, OML_O21 orders, and event notifications and streams. Outputs:
  ORU_R01 results, event notifications, and topic event notifications. At the core: a Process Manager (order to
  result), a Router and Translator (the TIE, to the Core Data Model) and topics and subscriptions (the broker).

- images/rox_mesh_hexagonal.svg: a mesh of ROXes joined by Messaging Bridges, each delivering locally inside its own
  information governance boundary.

After Alistair Cockburn, Hexagonal Architecture, and Hohpe and Woolf, Enterprise Integration Patterns.
Reuses draw() from ehr_hexagonal.py. Run: python3 scripts/rox_hexagonal.py
"""
import math

from data_mesh_planes import Svg, write, INK, MUTED, OPS, GOV, PIPE, PLAT, CMD, EVT, DOC
from ehr_hexagonal import draw

ROX = {
    "alt": "The Regional Orchestration Exchange as a hexagonal architecture, an evolution of the Trust Integration Engine and the Topics Broker (Pub/Sub): ADT and PIX, OML_O21 orders and event notifications and streams in; ORU_R01 results, event notifications and topic event notifications out",
    "title": "Regional Orchestration Exchange: a TIE and a topic broker, for a region",
    "subtitle": "Orders and events in; results, events and topic notifications out. It orchestrates the regional workflow, order to result.",
    "core": "ROX",
    "core_sub": "Regional Orchestration Exchange",
    "boxes": [("Process Manager", ["orchestrates order to result"]),
              ("Router and Translator", ["between formats, not within"]),
              ("Topics and subscriptions", ["the broker: who wants what"])],
    "left_actor": {"top": 250, "bottom": 560, "title": "Participants", "colour": OPS,
                   "sub": ["Trusts, GP and national", "services: each connects", "once, through its own", "TIE or API"],
                   "note": ["orders placed;", "events raised"]},
    "left": [("ADT, PIX ITI-8", "in: patients", 300, EVT, False, 1),
             ("OML_O21", "in: orders", 390, CMD, False, 0),
             ("Events", "in: events, streams", 490, EVT, False, 2)],
    "right_actor": {"top": 230, "bottom": 540, "title": "Recipients", "colour": PIPE,
                    "sub": ["order placers,", "laboratories,", "subscribers"],
                    "note": ["HL7 v2 or FHIR,", "as each prefers"]},
    "right": [("ORU_R01", "out: results", 290, DOC, 0, "out"),
              ("Events", "out: to a recipient", 385, EVT, 0, "out"),
              ("Topic events", "out: subscribers", 480, PIPE, 2, "out")],
    "left_head": "In", "right_head": "Out",
    "band": ("An evolution of the Trust Integration Engine and the Topics Broker (Pub/Sub), at regional scale",
             "Stricter than a TIE: conformant HL7 v2, FHIR and IHE in; it translates between formats, not within them"),
    "legend": [("event", EVT), ("command (order)", CMD), ("document (result)", DOC), ("topic", PIPE), ("core", PLAT)],
    "legend_x": 250,
    "source": "After Alistair Cockburn, Hexagonal Architecture, and Hohpe and Woolf: Message Broker, Publish-Subscribe Channel, Process Manager",
}

def mesh():
    s = Svg(1000, 720, "A mesh of Regional Orchestration Exchanges: four ROXes joined by Messaging Bridges, each delivering locally to its own participants inside its own information governance boundary; an order from a Trust in region A reaches a laboratory in region C through ROX A and ROX C")
    s.text(500, 34, "A mesh of ROXes: each delivers locally", 22, INK, bold=True)
    s.text(500, 57, "Each region owns its ROX, its participants and its data sharing agreements. Only what must cross a boundary crosses.", 12, MUTED)

    def hexagon(cx, cy, r):
        pts = [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in (30, 90, 150, 210, 270, 330)]
        s.a('<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts) +
            f'" fill="#fff" stroke="{GOV}" stroke-width="3"/>')

    roxes = {"A": (330, 230), "B": (670, 230), "C": (330, 500), "D": (670, 500)}
    # information governance boundaries, one per region
    for k, (x, y) in roxes.items():
        bx = x - 290 if x < 500 else x - 110
        s.a(f'<rect x="{bx}" y="{y - 115}" width="400" height="230" rx="16" fill="{GOV}" fill-opacity="0.05" stroke="{GOV}" stroke-width="1.5" stroke-dasharray="6 5"/>')
        s.text(bx + (14 if x < 500 else 386), y - 97, f"Region {k}: IG boundary", 10, GOV, "start" if x < 500 else "end", True)
    # bridges between every pair
    pairs = [("A", "B"), ("C", "D"), ("A", "C"), ("B", "D"), ("A", "D"), ("B", "C")]
    for a, b in pairs:
        (x1, y1), (x2, y2) = roxes[a], roxes[b]
        hl = (a, b) == ("A", "C")
        s.a(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{PIPE if hl else MUTED}" stroke-width="{4 if hl else 2}"/>')
    s.chip(500, 222, "Messaging Bridge", PLAT)
    s.chip(500, 365, "routes shared by Gossip", PLAT)
    for k, (x, y) in roxes.items():
        hexagon(x, y, 72)
        s.text(x, y - 8, f"ROX {k}", 14, GOV, bold=True)
        s.text(x, y + 10, "local delivery", 10, MUTED)
    # local participants
    parts = {"A": ["Trust A1", "Trust A2", "GP practices"], "C": ["Laboratory C1", "Trust C2", "GP practices"],
             "B": ["Trust B1", "Laboratory B2", "GP practices"], "D": ["Trust D1", "Trust D2", "Imaging D3"]}
    for k, names in parts.items():
        x, y = roxes[k]
        left = x < 500
        px = 60 if left else 840
        for i, n in enumerate(names):
            py = y - 70 + i * 52
            s.box(px, py, 100, 36, n, [], OPS if "Laboratory" not in n else CMD)
            if left:
                s.a(f'<line x1="{px + 100}" y1="{py + 18}" x2="{x - 62}" y2="{y}" stroke="{OPS}" stroke-width="1.5"/>')
            else:
                s.a(f'<line x1="{px}" y1="{py + 18}" x2="{x + 62}" y2="{y}" stroke="{OPS}" stroke-width="1.5"/>')
    # example route
    s.chip(282, 365, "order: Trust A1 to Laboratory C1", PIPE)

    s.a(f'<rect x="40" y="636" width="920" height="44" rx="8" fill="{GOV}" fill-opacity="0.08" stroke="{GOV}" stroke-width="1.5"/>')
    s.text(500, 654, "Conway's law: the network mirrors the organisations that run it, and that is used, not fought", 12, INK, bold=True)
    s.text(500, 671, "Each ROX keeps local delivery, local agreements and local governance; regions agree only what crosses between them", 11, MUTED)
    s.text(500, 704, "After Hohpe and Woolf, Messaging Bridge; the Handbook, Chapter 9: Gossip; Melvin Conway, How Do Committees Invent? (1968)", 10, MUTED)
    return s.svg()


if __name__ == "__main__":
    write(draw(ROX), "rox_hexagonal")
    write(mesh(), "rox_mesh_hexagonal")
