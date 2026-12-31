"""Generate the Health Infrastructure Patterns diagram for the Trust Integration Engine:

- images/tie_hexagonal.svg: the TIE drawn as a hexagonal architecture (ports and adapters). At the core a
  Message Store (the persisted queue), a Message Router and a Message Translator; inbound ports on the left
  take HL7 v2 from the PAS (ADT, the IHE PIX Patient Identity Feed), the EPR (ORM_O01, OML_O21), the LIMS
  (ORU_R01) and document sources; outbound ports on the right distribute ADT, orders, results and
  MDM_T02 documents, each in the variant of HL7 v2 its recipient expects.

After Alistair Cockburn, Hexagonal Architecture, and Hohpe and Woolf, Enterprise Integration Patterns.
Reuses the drawing helpers in data_mesh_planes.py. Run: python3 scripts/tie_hexagonal.py
"""
import math

from data_mesh_planes import Svg, write, INK, MUTED, OPS, ANA, GOV, PLAT, CMD, EVT, DOC


def hexagonal():
    s = Svg(1000, 700, "The Trust Integration Engine as a hexagonal architecture: a Message Broker with a Message Store, routing and translation at its core, and HL7 v2 ports and adapters for each system")
    s.text(500, 34, "The Trust Integration Engine: a Message Broker, drawn as a hexagon", 22, INK, bold=True)
    s.text(500, 57, "Each system connects once, in its own variant of HL7 v2. The core stores, routes and translates; the ports adapt.", 12, MUTED)

    cx, cy, r = 500, 375, 245
    pts = [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in (30, 90, 150, 210, 270, 330)]
    s.a('<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts) +
        f'" fill="{GOV}" fill-opacity="0.06" stroke="{GOV}" stroke-width="3"/>')
    s.text(cx, 196, "Trust Integration Engine", 15, GOV, bold=True)
    s.text(cx, 212, "Message Broker: the core", 11, MUTED)

    # core: store -> router -> translator
    s.box(400, 226, 200, 60, "Message Store", ["the persisted queue:", "view, audit, resend"], PLAT)
    s.box(400, 316, 200, 50, "Message Router", ["who gets this message?"], PLAT)
    s.box(400, 396, 200, 50, "Message Translator", ["into each recipient's variant"], PLAT)
    s.arrow(500, 286, 500, 316, PLAT, 2.5)
    s.arrow(500, 366, 500, 396, PLAT, 2.5)
    s.text(cx, 500, "point-to-point channels in and out;", 10, MUTED)
    s.text(cx, 514, "MLLP, files, web services", 10, MUTED)


    ins = [
        ("PAS", ["ADT: the PIX Patient", "Identity Feed (ITI-8)"], EVT, "ADT^A01, A08, A40"),
        ("EPR / order comms", ["orders"], CMD, "ORM_O01, OML_O21"),
        ("LIMS", ["results"], DOC, "ORU_R01"),
        ("Document sources", ["letters, reports, PDFs"], DOC, "MDM, ORU with PDF"),
    ]
    outs = [
        ("Patient systems", ["EPR, LIMS, RIS, EDMS:", "ADT, PIX"], EVT, "ADT"),
        ("LIMS, RIS", ["orders, in their variant"], CMD, "ORM_O01, OML_O21"),
        ("EPR, GP, ICS record", ["results"], DOC, "ORU_R01"),
        ("EPR, EDMS", ["documents"], DOC, "MDM_T02"),
    ]
    ys = [195, 300, 405, 510]

    def edge_x(y, side):
        """x where a horizontal line at y meets the hexagon, on the left (-1) or right (+1) side."""
        half = r * math.cos(math.radians(30))
        d = abs(y - cy)
        off = half if d <= r / 2 else half * (r - d) / (r / 2)
        return cx + side * off

    for (t, sub, col, msg), y in zip(ins, ys):
        yc = y + 33
        px = edge_x(yc, -1)
        s.box(30, y, 170, 66, t, sub, col)
        s.a(f'<rect x="{px - 8:.1f}" y="{yc - 10}" width="16" height="20" rx="3" fill="#fff" stroke="{col}" stroke-width="2.5"/>')
        s.arrow(200, yc, px - 8, yc, col, 2.5)
        w = 10 + 6.2 * len(msg)
        s.chip(max((200 + px - 8) / 2, 200 + w / 2 + 6), yc - 16, msg, col)
        s.a(f'<line x1="{px + 8:.1f}" y1="{yc}" x2="400" y2="256" stroke="{MUTED}" stroke-width="1" stroke-dasharray="3 4"/>')
    for (t, sub, col, msg), y in zip(outs, ys):
        yc = y + 33
        px = edge_x(yc, 1)
        s.box(800, y, 170, 66, t, sub, col)
        s.a(f'<rect x="{px - 8:.1f}" y="{yc - 10}" width="16" height="20" rx="3" fill="#fff" stroke="{col}" stroke-width="2.5"/>')
        s.arrow(px + 8, yc, 800, yc, col, 2.5)
        w = 10 + 6.2 * len(msg)
        s.chip(min((px + 8 + 800) / 2, 800 - w / 2 - 6), yc - 16, msg, col)
        s.a(f'<line x1="600" y1="421" x2="{px - 8:.1f}" y2="{yc}" stroke="{MUTED}" stroke-width="1" stroke-dasharray="3 4"/>')

    s.text(115, 180, "Inbound adapters", 13, INK, bold=True)
    s.text(885, 180, "Outbound adapters", 13, INK, bold=True)
    # legend
    lx = 270
    for t, col in (("event (ADT, PIX)", EVT), ("command (order)", CMD), ("document (result, report)", DOC), ("core pattern", PLAT)):
        s.a(f'<rect x="{lx}" y="636" width="14" height="14" rx="3" fill="{col}"/>')
        s.text(lx + 20, 648, t, 11, INK, "start")
        lx += 20 + 7 * len(t) + 26
    s.text(500, 684, "After Alistair Cockburn, Hexagonal Architecture, and Hohpe and Woolf, Enterprise Integration Patterns", 10, MUTED)
    return s.svg()


if __name__ == "__main__":
    write(hexagonal(), "tie_hexagonal")
