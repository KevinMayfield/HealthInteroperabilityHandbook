"""Generate the Health Infrastructure Patterns diagram for IHE XDS (Cross-Enterprise Document Sharing):

- images/xds_hexagonal.svg: XDS drawn as a hexagonal architecture (ports and adapters). At the core an EDMS,
  logically split into a Document Registry (metadata) and a Document Repository (the documents), which may be
  physically split. Inbound ports: the patient identity feed (PIX, ITI-8) and the document feed (MDM_T02, as
  generally accepted, or the official ITI-41, or MHD ITI-65). Outbound ports: the standard API for document
  consumers, find (ITI-18 or MHD ITI-67) and retrieve (ITI-43 or MHD ITI-68).

After Alistair Cockburn, Hexagonal Architecture, and IHE ITI XDS.b and MHD.
Reuses the drawing helpers in data_mesh_planes.py. Run: python3 scripts/xds_hexagonal.py
"""
import math

from data_mesh_planes import Svg, write, INK, MUTED, OPS, GOV, PLAT, EVT, DOC


def hexagonal():
    s = Svg(1000, 700, "IHE XDS as a hexagonal architecture: an EDMS split into a Document Registry and a Document Repository, fed by a patient identity feed and a document feed, and read through a standard find and retrieve API")
    s.text(500, 34, "IHE XDS: an EDMS split into a registry and a repository", 22, INK, bold=True)
    s.text(500, 57, "Documents are registered once and fetched when needed, instead of pushed as copies to every system.", 12, MUTED)

    cx, cy, r = 500, 375, 245
    pts = [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in (30, 90, 150, 210, 270, 330)]
    s.a('<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts) +
        f'" fill="{GOV}" fill-opacity="0.06" stroke="{GOV}" stroke-width="3"/>')
    s.text(cx, 196, "EDMS: XDS", 15, GOV, bold=True)
    s.text(cx, 212, "logically two actors; may be physically split", 11, MUTED)

    REG, REP = (400, 236, 200, 66), (400, 396, 200, 66)
    s.box(*REG, "Document Registry", ["metadata: which documents", "exist, for which patient"], PLAT)
    s.box(*REP, "Document Repository", ["the documents themselves"], PLAT)
    s.a(f'<line x1="410" y1="349" x2="590" y2="349" stroke="{MUTED}" stroke-width="1.5" stroke-dasharray="5 5"/>')
    s.arrow(500, 396, 500, 302, PLAT, 2.5)
    s.chip(546, 326, "ITI-42", PLAT)
    s.text(cx, 500, "ITI-42: the repository registers", 10, MUTED)
    s.text(cx, 514, "each document's metadata", 10, MUTED)

    def edge_x(y, side):
        half = r * math.cos(math.radians(30))
        d = abs(y - cy)
        off = half if d <= r / 2 else half * (r - d) / (r / 2)
        return cx + side * off

    def port(px, yc, col):
        s.a(f'<rect x="{px - 8:.1f}" y="{yc - 10}" width="16" height="20" rx="3" fill="#fff" stroke="{col}" stroke-width="2.5"/>')

    def wire(x1, y1, x2, y2):
        s.a(f'<line x1="{x1:.1f}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{MUTED}" stroke-width="1" stroke-dasharray="3 4"/>')

    # inbound: (title, sub, colour, chip, y, target core point)
    ins = [
        ("PAS, via the TIE", ["patient identity source"], EVT, "ADT: PIX ITI-8", 195, (400, 262)),
        ("Document sources", ["EPR, LIMS, RIS, via the TIE"], DOC, "MDM_T02", 330, (400, 420)),
        ("Document sources (IHE)", ["XDS or FHIR systems"], DOC, "ITI-41 or ITI-65", 465, (400, 440)),
    ]
    for t, sub, col, msg, y, (tx, ty) in ins:
        yc = y + 33
        px = edge_x(yc, -1)
        s.box(30, y, 170, 66, t, sub, col)
        port(px, yc, col)
        s.arrow(200, yc, px - 8, yc, col, 2.5)
        w = 10 + 6.2 * len(msg)
        s.chip(max((200 + px - 8) / 2, 200 + w / 2 + 6), yc - 16, msg, col)
        wire(px + 8, yc, tx, ty)
    s.text(115, 488 + 70, "MDM_T02 is generally accepted;", 10, MUTED)
    s.text(115, 572, "ITI-41 is the official feed", 10, MUTED)

    # outbound: the standard API for document consumers
    s.box(850, 240, 120, 250, "Document", ["consumers:", "EPR, clinical", "viewers, shared", "care record,", "portals"], OPS)
    outs = [
        ("ITI-18 or ITI-67", 290, (600, 262)),
        ("ITI-43 or ITI-68", 440, (600, 430)),
    ]
    for msg, yc, (tx, ty) in outs:
        px = edge_x(yc, 1)
        port(px, yc, OPS)
        s.arrow(px + 8, yc, 850, yc, OPS, 2.5, both=True)
        s.chip((px + 8 + 850) / 2, yc - 16, msg, OPS)
        s.text((px + 8 + 850) / 2, yc + 18, "find" if yc < 375 else "retrieve", 10, OPS, bold=True)
        wire(tx, ty, px - 8, yc)

    s.text(115, 180, "Feeds in", 13, INK, bold=True)
    s.text(880, 180, "Standard API", 13, INK, bold=True)
    s.text(880, 198, "XDS (SOAP) or MHD (FHIR)", 10, MUTED)

    lx = 300
    for t, col in (("patient identity (event)", EVT), ("document feed", DOC), ("API: find and retrieve", OPS), ("core actor", PLAT)):
        s.a(f'<rect x="{lx}" y="636" width="14" height="14" rx="3" fill="{col}"/>')
        s.text(lx + 20, 648, t, 11, INK, "start")
        lx += 20 + 6.3 * len(t) + 24
    s.text(500, 684, "After Alistair Cockburn, Hexagonal Architecture, and IHE ITI XDS.b and MHD", 10, MUTED)
    return s.svg()


if __name__ == "__main__":
    write(hexagonal(), "xds_hexagonal")
