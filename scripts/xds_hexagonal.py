"""Generate the Health Infrastructure Patterns diagram for IHE XDS (Cross-Enterprise Document Sharing):

- images/xds_hexagonal.svg: XDS drawn as a hexagonal architecture (ports and adapters). At the core an EDMS,
  logically split into a Document Registry (metadata) and a Document Repository (the documents), which may be
  physically split. Inbound ports: the patient identity feed (PIX, ITI-8) and the document feed (MDM_T02, as
  generally accepted, or the official ITI-41, or MHD ITI-65). Outbound ports: the standard API for document
  consumers, find (ITI-18 or MHD ITI-67) and retrieve (ITI-43 or MHD ITI-68).

- images/xds_mhd_hexagonal.svg: XDS modernised: the same core, with an MHD facade adding FHIR ports (ITI-65 in;
  ITI-67 and ITI-68 out) alongside the XDS ports.
- images/xca_hexagonal.svg: IHE XCA: community A's Initiating Gateway scatters ITI-38 queries and ITI-39
  retrieves to the Responding Gateways of communities B and C and gathers the answers (EIP Scatter-Gather).

After Alistair Cockburn, Hexagonal Architecture, and IHE ITI XDS.b, MHD and XCA.
Reuses the drawing helpers in data_mesh_planes.py. Run: python3 scripts/xds_hexagonal.py
"""
import math

from data_mesh_planes import Svg, write, INK, MUTED, OPS, GOV, PLAT, PIPE, EVT, DOC


def hexagonal(mhd=False):
    """XDS as a hexagon. With mhd=True, the same core with IHE MHD (FHIR) ports and a facade added."""
    if mhd:
        s = Svg(1000, 700, "XDS modernised with IHE MHD: the same Document Registry and Document Repository, with an MHD facade adding FHIR ports: Provide Document Bundle in, and Find Document References and Retrieve Document out, alongside the XDS ports")
        s.text(500, 34, "XDS modernised: MHD adds FHIR ports to the same core", 22, INK, bold=True)
        s.text(500, 57, "The registry and repository don't change. An MHD facade maps FHIR DocumentReference to and from XDS metadata.", 12, MUTED)
    else:
        s = Svg(1000, 700, "IHE XDS as a hexagonal architecture: an EDMS split into a Document Registry and a Document Repository, fed by a patient identity feed and a document feed, and read through a standard find and retrieve API")
        s.text(500, 34, "IHE XDS: an EDMS split into a registry and a repository", 22, INK, bold=True)
        s.text(500, 57, "Documents are registered once and fetched when needed, instead of pushed as copies to every system.", 12, MUTED)

    cx, cy, r = 500, 375, 245
    pts = [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in (30, 90, 150, 210, 270, 330)]
    s.a('<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts) +
        f'" fill="{GOV}" fill-opacity="0.06" stroke="{GOV}" stroke-width="3"/>')
    s.text(cx, 196, "EDMS: XDS" + (" with MHD" if mhd else ""), 15, GOV, bold=True)
    s.text(cx, 212, "logically two actors; may be physically split", 11, MUTED)

    REG, REP = (400, 236, 200, 66), (400, 396, 200, 66)
    s.box(*REG, "Document Registry", ["metadata: which documents", "exist, for which patient"], PLAT)
    s.box(*REP, "Document Repository", ["the documents themselves"], PLAT)
    s.a(f'<line x1="410" y1="349" x2="590" y2="349" stroke="{MUTED}" stroke-width="1.5" stroke-dasharray="5 5"/>')
    s.arrow(500, 396, 500, 302, PLAT, 2.5)
    s.chip(546, 326, "ITI-42", PLAT)
    if mhd:
        s.box(400, 482, 200, 50, "MHD facade", ["FHIR DocumentReference", "to and from XDS metadata"], PIPE)
        s.arrow(500, 482, 500, 462, PIPE, 2)
    else:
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
    if mhd:
        ins = [
            ("PAS, via the TIE", ["patient identity source"], EVT, "ADT: PIX ITI-8", 180, (400, 262)),
            ("Document sources", ["EPR, LIMS, RIS, via the TIE"], DOC, "MDM_T02", 290, (400, 420)),
            ("XDS document sources", ["XDS systems"], DOC, "ITI-41", 400, (400, 440)),
            ("FHIR document sources", ["apps, FHIR systems"], PIPE, "MHD ITI-65", 510, (400, 507)),
        ]
    else:
        ins = [
            ("PAS, via the TIE", ["patient identity source"], EVT, "ADT: PIX ITI-8", 195, (400, 262)),
            ("Document sources", ["EPR, LIMS, RIS, via the TIE"], DOC, "MDM_T02", 330, (400, 420)),
            ("XDS document sources", ["XDS systems"], DOC, "ITI-41", 465, (400, 440)),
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
    if not mhd:
        s.text(115, 558, "MDM_T02 is generally accepted;", 10, MUTED)
        s.text(115, 572, "ITI-41 is the official feed", 10, MUTED)

    # outbound: the standard API for document consumers
    if mhd:
        s.box(850, 230, 120, 120, "XDS", ["consumers:", "EPR, viewers,", "shared care", "record"], OPS)
        s.box(850, 400, 120, 120, "FHIR", ["consumers:", "apps, portals,", "national services"], PIPE)
        outs = [
            ("ITI-18", 265, (600, 262), "find (SOAP)", OPS, 850),
            ("ITI-43", 320, (600, 430), "retrieve (SOAP)", OPS, 850),
            ("ITI-67", 430, (600, 507), "find (FHIR)", PIPE, 850),
            ("ITI-68", 490, (600, 507), "retrieve (FHIR)", PIPE, 850),
        ]
    else:
        s.box(850, 240, 120, 250, "Document", ["consumers:", "EPR, clinical", "viewers, shared", "care record,", "portals"], OPS)
        outs = [
            ("ITI-18", 290, (600, 262), "find", OPS, 850),
            ("ITI-43", 440, (600, 430), "retrieve", OPS, 850),
        ]
    for msg, yc, (tx, ty), label, col, bx in outs:
        px = edge_x(yc, 1)
        port(px, yc, col)
        s.arrow(px + 8, yc, bx, yc, col, 2.5, both=True)
        s.chip((px + 8 + bx) / 2, yc - 14, msg, col)
        s.text((px + 8 + bx) / 2, yc + 16, label, 10, col, bold=True)
        wire(tx, ty, px - 8, yc)

    s.text(115, 165 if mhd else 180, "Feeds in", 13, INK, bold=True)
    s.text(880, 180, "Standard API", 13, INK, bold=True)
    s.text(880, 198, "XDS (SOAP)" + (" and MHD (FHIR REST)" if mhd else ""), 10, MUTED)

    legend = [("patient identity (event)", EVT), ("document feed", DOC), ("XDS API", OPS), ("core actor", PLAT)]
    if mhd:
        legend.append(("MHD: added", PIPE))
    lx = 260 if mhd else 320
    for t, col in legend:
        s.a(f'<rect x="{lx}" y="636" width="14" height="14" rx="3" fill="{col}"/>')
        s.text(lx + 20, 648, t, 11, INK, "start")
        lx += 20 + 6.3 * len(t) + 24
    s.text(500, 684, "After Alistair Cockburn, Hexagonal Architecture, and IHE ITI XDS.b" + (" and MHD" if mhd else ""), 10, MUTED)
    return s.svg()


def xca():
    s = Svg(1100, 680, "IHE XCA as a hexagonal architecture: community A's Initiating Gateway scatters each query and retrieve to the Responding Gateways of communities B and C and gathers the results")
    s.text(550, 34, "IHE XCA: one query, every community (Scatter-Gather)", 22, INK, bold=True)
    s.text(550, 57, "The Initiating Gateway sends each query to every community's Responding Gateway, then aggregates the answers.", 12, MUTED)

    def hexagon(cx, cy, r, colour, width=3):
        pts = [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in (30, 90, 150, 210, 270, 330)]
        s.a('<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts) +
            f'" fill="{colour}" fill-opacity="0.06" stroke="{colour}" stroke-width="{width}"/>')

    def port(px, yc, col):
        s.a(f'<rect x="{px - 8:.1f}" y="{yc - 10}" width="16" height="20" rx="3" fill="#fff" stroke="{col}" stroke-width="2.5"/>')

    def wire(x1, y1, x2, y2):
        s.a(f'<line x1="{x1:.1f}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{MUTED}" stroke-width="1" stroke-dasharray="3 4"/>')

    # community A
    cx, cy, r = 470, 370, 250
    half = r * math.cos(math.radians(30))
    hexagon(cx, cy, r, GOV)
    s.text(cx, 176, "Community A: XDS", 15, GOV, bold=True)
    s.text(cx, 192, "a region, or a country", 11, MUTED)
    s.box(290, 236, 170, 56, "Document Registry", ["metadata"], PLAT)
    s.box(290, 446, 170, 56, "Document Repository", ["documents"], PLAT)
    s.arrow(375, 446, 375, 292, PLAT, 2.5)
    s.chip(375, 330, "ITI-42", PLAT)
    s.box(505, 330, 165, 80, "Initiating Gateway", ["Scatter-Gather:", "broadcast, then", "aggregate"], PIPE)
    s.text(cx, 548, "A also has a Responding Gateway,", 10, MUTED)
    s.text(cx, 562, "so B and C can query A in turn", 10, MUTED)

    # local consumer
    lx = cx - half
    s.box(30, 330, 140, 80, "Document consumer", ["EPR, viewer,", "shared care record"], OPS)
    port(lx, 370, OPS)
    s.arrow(170, 370, lx - 8, 370, OPS, 2.5, both=True)
    s.chip((170 + lx - 8) / 2, 352, "ITI-18/43", OPS)
    wire(lx + 8, 370, 290, 264)
    wire(lx + 8, 370, 290, 474)
    s.a(f'<path d="M{lx + 8:.1f} 370 C 330 370, 330 395, 505 395" fill="none" stroke="{MUTED}" stroke-width="1" stroke-dasharray="3 4"/>')
    s.text(100, 432, "asks once, for local", 10, MUTED)
    s.text(100, 446, "and remote documents", 10, MUTED)

    # communities B and C
    rx = cx + half
    port(rx, 370, PIPE)
    s.a(f'<line x1="670" y1="370" x2="{rx - 8:.1f}" y2="370" stroke="{PIPE}" stroke-width="2"/>')
    for name, ry in (("Community B", 220), ("Community C", 520)):
        bx, br = 960, 100
        hexagon(bx, ry, br, GOV, 2.5)
        ex = bx - br * math.cos(math.radians(30))
        port(ex, ry, PIPE)
        s.text(bx + 8, ry - 22, name, 13, GOV, bold=True)
        s.text(bx + 8, ry - 2, "Responding Gateway", 11, PIPE, bold=True)
        s.text(bx + 8, ry + 16, "registry, repositories", 10, MUTED)
        s.arrow(rx + 8, 370, ex - 8, ry, PIPE, 3, both=True)
    s.chip(785, 268, "ITI-38, ITI-39", PIPE)
    s.chip(785, 478, "ITI-38, ITI-39", PIPE)
    s.text(800, 366, "scatter to every", 11, PIPE, bold=True)
    s.text(800, 382, "community, gather", 11, PIPE, bold=True)
    s.text(800, 398, "the answers", 11, PIPE, bold=True)
    s.text(800, 420, "ITI-38 query, ITI-39 retrieve", 10, MUTED)

    lgx = 300
    for t, col in (("local XDS API", OPS), ("XCA: Scatter-Gather", PIPE), ("core actor", PLAT), ("community", GOV)):
        s.a(f'<rect x="{lgx}" y="626" width="14" height="14" rx="3" fill="{col}"/>')
        s.text(lgx + 20, 638, t, 11, INK, "start")
        lgx += 20 + 6.3 * len(t) + 30
    s.text(550, 668, "After IHE ITI Cross-Community Access (XCA) and Hohpe and Woolf, Enterprise Integration Patterns: Scatter-Gather", 10, MUTED)
    return s.svg()


if __name__ == "__main__":
    write(hexagonal(), "xds_hexagonal")
    write(hexagonal(mhd=True), "xds_mhd_hexagonal")
    write(xca(), "xca_hexagonal")
