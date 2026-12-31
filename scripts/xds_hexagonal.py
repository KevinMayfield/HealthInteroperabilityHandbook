"""Generate the Health Infrastructure Patterns diagrams for the Document Registry and Repository (IHE XDS, MHD) and
Cross-Community Document Sharing (IHE XCA):

- images/xds_hexagonal.svg: XDS drawn as a hexagonal architecture (ports and adapters). At the core an EDMS,
  logically split into a Document Registry (metadata) and a Document Repository (the documents), which may be
  physically split. Inbound ports: the patient identity feed (PIX, ITI-8) and the document feed (MDM_T02, as
  generally accepted, or the official ITI-41, or MHD ITI-65). Outbound ports: the standard API for document
  consumers, find (ITI-18 or MHD ITI-67) and retrieve (ITI-43 or MHD ITI-68).

- images/xds_mhd_hexagonal.svg: XDS modernised: the same core, with MHD ports added directly to the registry and repository (ITI-65, ITI-105 in;
  ITI-67 and ITI-68 out) alongside the XDS ports.
- images/xca_hexagonal.svg: IHE XCA: community A's Initiating Gateway scatters ITI-38 queries and ITI-39
  retrieves to the Responding Gateways of communities B and C and gathers the answers (EIP Scatter-Gather).
- images/xca_mhd_hexagonal.svg: XCA with SOAP and RESTful side by side: the consumer may use ITI-18/43 or ITI-67/68;
  Responding Gateways that stay with SOAP, offer both, or are RESTful only; the same Scatter-Gather.

After Alistair Cockburn, Hexagonal Architecture, and IHE ITI XDS.b, MHD and XCA.
Reuses the drawing helpers in data_mesh_planes.py. Run: python3 scripts/xds_hexagonal.py
"""
import math

from data_mesh_planes import Svg, write, INK, MUTED, OPS, GOV, PLAT, PIPE, EVT, DOC


def hexagonal(mhd=False):
    """XDS as a hexagon. With mhd=True, the same core with IHE MHD (FHIR) ports and a facade added."""
    if mhd:
        s = Svg(1000, 764, "XDS modernised with IHE MHD: the same Document Registry and Document Repository, with MHD ports added directly to them: Provide Document Bundle in, and Find Document References and Retrieve Document out, alongside the XDS ports")
        s.text(500, 34, "XDS modernised: MHD adds FHIR ports to the same core", 22, INK, bold=True)
        s.text(500, 57, "The core doesn't change. MHD's ports reach the registry and repository directly, natively or through a facade.", 12, MUTED)
    else:
        s = Svg(1000, 764, "IHE XDS as a hexagonal architecture: an EDMS split into a Document Registry and a Document Repository, fed by a patient identity feed and a document feed, and read through a standard find and retrieve API")
        s.text(500, 34, "IHE XDS: an EDMS split into a registry and a repository", 22, INK, bold=True)
        s.text(500, 57, "Documents are registered once and fetched when needed, instead of pushed as copies to every system.", 12, MUTED)

    cx, cy, r = 500, 375, 245
    pts = [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in (30, 90, 150, 210, 270, 330)]
    s.a('<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts) +
        f'" fill="{GOV}" fill-opacity="0.06" stroke="{GOV}" stroke-width="3"/>')
    s.text(cx, 196, "EDMS: XDS" + (" with MHD" if mhd else ""), 15, GOV, bold=True)
    s.text(cx, 212, "XDS actors: native, or a facade on the EDMS", 11, MUTED)

    REG, REP = (400, 236, 200, 66), (400, 396, 200, 66)
    s.box(*REG, "Document Registry", ["the index: which documents", "exist, for which patient"], PLAT)
    s.box(*REP, "Document Repository", ["the store: the documents"], PLAT)
    s.a(f'<line x1="410" y1="349" x2="590" y2="349" stroke="{MUTED}" stroke-width="1.5" stroke-dasharray="5 5"/>')
    s.arrow(500, 396, 500, 302, PLAT, 2.5)
    s.chip(546, 326, "ITI-42", PLAT)
    s.text(436, 343, "may be split", 9, MUTED)
    if mhd:
        s.text(cx, 492, "MHD ports go straight to the registry", 10, PIPE, bold=True)
        s.text(cx, 506, "and repository: native, or a facade", 10, PIPE, bold=True)
        s.text(cx, 524, "ITI-65 or ITI-105 to the repository, which", 10, MUTED)
        s.text(cx, 538, "registers with ITI-42; ITI-67 to the registry;", 10, MUTED)
        s.text(cx, 552, "ITI-68 to the repository", 10, MUTED)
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

    def actor(x, y, w, h, title, sub, note, col):
        """A tall actor box: one actor, several ports."""
        s.a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#fff" stroke="{col}" stroke-width="2.5"/>')
        s.text(x + w / 2, y + 24, title, 12, INK, bold=True)
        s.text(x + w / 2, y + 38, "IHE actor", 9, col, bold=True)
        for i, t in enumerate(sub):
            s.text(x + w / 2, y + 58 + i * 13, t, 10, MUTED)
        for i, t in enumerate(note):
            s.text(x + w / 2, y + h - 14 - (len(note) - 1 - i) * 13, t, 10, col, bold=True)

    # inbound: the Patient Identity Source, and one Document Source with several formats
    s.box(30, 180, 150, 66, "Patient Identity Source", ["PAS, via the TIE"], EVT)
    yc = 213
    px = edge_x(yc, -1)
    port(px, yc, EVT)
    s.arrow(180, yc, px - 8, yc, EVT, 2.5)
    s.chip(max((180 + px - 8) / 2, 180 + 50), yc - 16, "ADT: PIX ITI-8", EVT)
    wire(px + 8, yc, 400, 262)

    if mhd:
        feeds = [("HL7 v2 MDM_T02", "via the TIE", 330, (400, 420), DOC),
                 ("XDS ITI-41", "SOAP", 430, (400, 440), DOC),
                 ("MHD ITI-65, ITI-105", "FHIR REST", 530, (400, 450), PIPE)]
        top, bottom = 280, 580
    else:
        feeds = [("HL7 v2 MDM_T02", "via the TIE", 350, (400, 420), DOC),
                 ("XDS ITI-41", "SOAP", 470, (400, 440), DOC)]
        top, bottom = 290, 530
    actor(30, top, 150, bottom - top, "Document Source", ["the document producer:", "EPR, LIMS, RIS, apps"],
          ["one document,", "one data model;", "the format varies"], DOC)
    for msg, how, yc, (tx, ty), col in feeds:
        px = edge_x(yc, -1)
        port(px, yc, col)
        s.arrow(180, yc, px - 8, yc, col, 2.5)
        w = 10 + 6.2 * len(msg)
        cxp = max((180 + px - 8) / 2, 180 + w / 2 + 6)
        s.chip(cxp, yc - 14, msg, col)
        s.text(cxp, yc + 16, how, 10, col, bold=True)
        wire(px + 8, yc, tx, ty)

    # outbound: one Document Consumer with several formats
    if mhd:
        outs = [("XDS ITI-18", 265, (600, 262), "find (SOAP)", OPS),
                ("XDS ITI-43", 320, (600, 430), "retrieve (SOAP)", OPS),
                ("MHD ITI-67", 430, (600, 290), "find (FHIR)", PIPE),
                ("MHD ITI-68", 490, (600, 450), "retrieve (FHIR)", PIPE)]
        top, bottom = 225, 540
    else:
        outs = [("XDS ITI-18", 290, (600, 262), "find", OPS),
                ("XDS ITI-43", 440, (600, 430), "retrieve", OPS)]
        top, bottom = 240, 490
    actor(850, top, 120, bottom - top, "Document", ["Consumer:", "EPR, viewers,", "shared care", "record, apps"],
          ["same query,", "same metadata"], OPS)
    for msg, yc, (tx, ty), label, col in outs:
        px = edge_x(yc, 1)
        port(px, yc, col)
        s.arrow(px + 8, yc, 850, yc, col, 2.5, both=True)
        s.chip((px + 8 + 850) / 2, yc - 14, msg, col)
        s.text((px + 8 + 850) / 2, yc + 16, label, 10, col, bold=True)
        wire(tx, ty, px - 8, yc)

    s.text(105, 165, "Feeds in", 13, INK, bold=True)
    s.text(910, 180, "Standard API", 13, INK, bold=True)
    s.text(910, 198, "XDS (SOAP)" + (" and MHD (FHIR)" if mhd else ""), 10, MUTED)

    # the data model is the same whatever the format
    s.a(f'<rect x="60" y="636" width="880" height="44" rx="8" fill="{DOC}" fill-opacity="0.08" stroke="{DOC}" stroke-width="1.5"/>')
    s.text(500, 654, "One data model, several formats: the document and its metadata (patient, unique id, type, author)", 12, INK, bold=True)
    s.text(500, 671, "TXA and OBX in HL7 v2 MDM_T02  =  DocumentEntry in XDS  =  DocumentReference in FHIR (MHD)", 11, MUTED)

    legend = [("patient identity (event)", EVT), ("document feed", DOC), ("XDS API", OPS), ("core actor", PLAT)]
    if mhd:
        legend.append(("MHD: added", PIPE))
    lx = 260 if mhd else 320
    for t, col in legend:
        s.a(f'<rect x="{lx}" y="702" width="14" height="14" rx="3" fill="{col}"/>')
        s.text(lx + 20, 714, t, 11, INK, "start")
        lx += 20 + 6.3 * len(t) + 24
    s.text(500, 748, "After Alistair Cockburn, Hexagonal Architecture, and IHE ITI XDS.b" + (" and MHD" if mhd else ""), 10, MUTED)
    return s.svg()


def xca(mhd=False):
    """XCA as Scatter-Gather. With mhd=True, ITI-67 and ITI-68 are used both by the consumer and between gateways."""
    if mhd:
        s = Svg(1100, 680, "XCA with MHD: the document consumer uses ITI-67 and ITI-68, and the Initiating Gateway scatters ITI-67 and ITI-68 to the other communities and gathers the results")
        s.text(550, 34, "XCA with MHD: ITI-67 and ITI-68 outside and inside (Scatter-Gather)", 22, INK, bold=True)
        s.text(550, 57, "The consumer finds and retrieves with FHIR; the Initiating Gateway uses the same transactions to every community.", 12, MUTED)
    else:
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
    s.text(cx, 176, "Community A: XDS" + (" with MHD" if mhd else ""), 15, GOV, bold=True)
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
    s.chip((170 + lx - 8) / 2, 352, "ITI-67/68" if mhd else "ITI-18/43", PIPE if mhd else OPS)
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
        s.text(bx + 8, ry + 16, "MHD Document Responder" if mhd else "registry, repositories", 10, MUTED)
        s.arrow(rx + 8, 370, ex - 8, ry, PIPE, 3, both=True)
    s.chip(785, 268, "ITI-67, ITI-68" if mhd else "ITI-38, ITI-39", PIPE)
    s.chip(785, 478, "ITI-67, ITI-68" if mhd else "ITI-38, ITI-39", PIPE)
    s.text(800, 366, "scatter to every", 11, PIPE, bold=True)
    s.text(800, 382, "community, gather", 11, PIPE, bold=True)
    s.text(800, 398, "the answers", 11, PIPE, bold=True)
    s.text(800, 420, "ITI-67 find, ITI-68 retrieve" if mhd else "ITI-38 query, ITI-39 retrieve", 10, MUTED)

    lgx = 300
    for t, col in (("local MHD API" if mhd else "local XDS API", OPS), ("XCA: Scatter-Gather", PIPE), ("core actor", PLAT), ("community", GOV)):
        s.a(f'<rect x="{lgx}" y="626" width="14" height="14" rx="3" fill="{col}"/>')
        s.text(lgx + 20, 638, t, 11, INK, "start")
        lgx += 20 + 6.3 * len(t) + 30
    s.text(550, 668, "After IHE ITI Cross-Community Access (XCA)" + (" and MHD" if mhd else "") + ", and Hohpe and Woolf, Enterprise Integration Patterns: Scatter-Gather", 10, MUTED)
    return s.svg()


def xca_mixed():
    """XCA with SOAP and RESTful side by side: each party chooses its own interface; the Scatter-Gather is the same."""
    s = Svg(1100, 790, "XCA with SOAP and RESTful side by side: the document consumer may use ITI-18/43 or ITI-67/68; the Initiating Gateway scatters to a Responding Gateway that stays with SOAP, one that offers both, and a new one that is RESTful only, and gathers the answers")
    s.text(550, 34, "XCA with MHD: SOAP and RESTful side by side (Scatter-Gather)", 22, INK, bold=True)
    s.text(550, 57, "Each party chooses its own interface. The consumer, the Initiating Gateway and each Responding Gateway can differ.", 12, MUTED)

    def hexagon(cx, cy, r, colour, width=3):
        pts = [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in (30, 90, 150, 210, 270, 330)]
        s.a('<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts) +
            f'" fill="{colour}" fill-opacity="0.06" stroke="{colour}" stroke-width="{width}"/>')

    def port(px, yc, col):
        s.a(f'<rect x="{px - 8:.1f}" y="{yc - 10}" width="16" height="20" rx="3" fill="#fff" stroke="{col}" stroke-width="2.5"/>')

    def wire(x1, y1, x2, y2):
        s.a(f'<line x1="{x1:.1f}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{MUTED}" stroke-width="1" stroke-dasharray="3 4"/>')

    SOAP, REST, BOTH = OPS, PIPE, GOV
    cx, cy, r = 470, 380, 250
    half = r * math.cos(math.radians(30))
    lx, rx = cx - half, cx + half
    hexagon(cx, cy, r, GOV)
    s.text(cx, 186, "Community A", 15, GOV, bold=True)
    s.text(cx, 202, "XDS, with or without MHD", 11, MUTED)
    s.box(290, 246, 170, 56, "Document Registry", ["metadata"], PLAT)
    s.box(290, 456, 170, 56, "Document Repository", ["documents"], PLAT)
    s.arrow(375, 456, 375, 302, PLAT, 2.5)
    s.chip(375, 340, "ITI-42", PLAT)
    s.box(505, 325, 165, 110, "Initiating Gateway", ["Scatter-Gather:", "to each community", "in the interface", "it offers"], PLAT)
    s.text(cx, 558, "A also has a Responding Gateway,", 10, MUTED)
    s.text(cx, 572, "SOAP, RESTful or both", 10, MUTED)

    # one Document Consumer actor, two interfaces
    s.a(f'<rect x="20" y="290" width="150" height="190" rx="8" fill="#fff" stroke="{OPS}" stroke-width="2.5"/>')
    s.text(95, 314, "Document Consumer", 12, INK, bold=True)
    s.text(95, 328, "IHE actor", 9, OPS, bold=True)
    for i, t in enumerate(["EPR, viewer, shared", "care record, apps"]):
        s.text(95, 348 + i * 13, t, 10, MUTED)
    for i, t in enumerate(["asks once, for local", "and remote documents"]):
        s.text(95, 452 + i * 13, t, 10, OPS, bold=True)
    for msg, how, yc, col in (("ITI-18/43", "SOAP", 345, SOAP), ("ITI-67/68", "RESTful", 425, REST)):
        port(lx, yc, col)
        s.arrow(170, yc, lx - 8, yc, col, 2.5, both=True)
        s.chip((170 + lx - 8) / 2, yc - 14, msg, col)
        s.text((170 + lx - 8) / 2, yc + 16, how, 10, col, bold=True)
        wire(lx + 8, yc, 290, 274)
        wire(lx + 8, yc, 290, 484)
        wire(lx + 8, yc, 505, 380)

    # three Responding Gateways, three choices
    comms = [("Community B", "stays with SOAP", "ITI-38, ITI-39", SOAP, 300, 170),
             ("Community C", "SOAP and RESTful", "ITI-38/39 or ITI-67/68", BOTH, 380, 380),
             ("Community D", "new: RESTful only", "ITI-67, ITI-68", REST, 460, 590)]
    for name, choice, msg, col, py, ry in comms:
        bx, br = 975, 85
        hexagon(bx, ry, br, GOV, 2.5)
        ex = bx - br * math.cos(math.radians(30))
        port(rx, py, col)
        wire(670, 380, rx - 8, py)
        port(ex, ry, col)
        s.text(bx + 6, ry - 18, name, 13, GOV, bold=True)
        s.text(bx + 6, ry + 0, "Responding Gateway", 10, INK, bold=True)
        s.text(bx + 6, ry + 16, choice, 10, col, bold=True)
        s.arrow(rx + 8, py, ex - 8, ry, col, 3, both=True)
        s.chip((rx + 8 + ex - 8) / 2, (py + ry) / 2 - 14, msg, col)

    s.a(f'<rect x="60" y="690" width="980" height="44" rx="8" fill="{GOV}" fill-opacity="0.08" stroke="{GOV}" stroke-width="1.5"/>')
    s.text(550, 708, "Not a choice between SOAP and REST: each party decides, and the Scatter-Gather is the same", 12, INK, bold=True)
    s.text(550, 725, "A consumer may keep SOAP; a Responding Gateway may stick with SOAP; a new one may offer only RESTful MHD", 11, MUTED)

    lgx = 330
    for t, col in (("SOAP (XDS, XCA)", SOAP), ("RESTful (MHD)", REST), ("both", BOTH), ("core actor", PLAT)):
        s.a(f'<rect x="{lgx}" y="748" width="14" height="14" rx="3" fill="{col}"/>')
        s.text(lgx + 20, 760, t, 11, INK, "start")
        lgx += 20 + 6.3 * len(t) + 30
    s.text(550, 782, "After IHE ITI XCA and MHD, and Hohpe and Woolf, Enterprise Integration Patterns: Scatter-Gather", 10, MUTED)
    return s.svg()


if __name__ == "__main__":
    write(hexagonal(), "xds_hexagonal")
    write(hexagonal(mhd=True), "xds_mhd_hexagonal")
    write(xca(), "xca_hexagonal")
    write(xca_mixed(), "xca_mhd_hexagonal")
