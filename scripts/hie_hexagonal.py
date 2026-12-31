"""Generate the Health Infrastructure Patterns diagrams for part 2 of the Health Information Exchange pattern:

- images/hie_federated_hexagonal.svg: a federated HIE, the HIE version of XCA. A consumer asks once (MHD ITI-67/68,
  IPA or QEDm); the HIE matches the patient in its Master Patient Index (PMIR), finds which EHRs hold records, scatters the request
  to each EHR's API (MHD and IPA, US Core, or GP Connect) and gathers one answer.
- images/hie_ccr_hexagonal.svg: a Centralised Clinical Repository, an evolution of the XDS Document Repository holding
  documents and resources. Data producers feed it with HL7 v2 MDM_T02, XDS ITI-41, MHD ITI-65 or ITI-105, or FHIR
  RESTful writes (shown with a caution); consumers find and retrieve with XDS, MHD, IPA or QEDm.

After Alistair Cockburn, Hexagonal Architecture; Hohpe and Woolf, Scatter-Gather; IHE XCA, XDS, MHD, MHDS and QEDm;
HL7 IPA. Reuses the drawing helpers in data_mesh_planes.py. Run: python3 scripts/hie_hexagonal.py
"""
import math

from data_mesh_planes import Svg, write, INK, MUTED, OPS, GOV, PLAT, PIPE, CMD, EVT, DOC


def hexagon(s, cx, cy, r, colour, width=3):
    pts = [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in (30, 90, 150, 210, 270, 330)]
    s.a('<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts) +
        f'" fill="{colour}" fill-opacity="0.06" stroke="{colour}" stroke-width="{width}"/>')


def edge(cx, cy, r):
    def edge_x(y, side):
        half = r * math.cos(math.radians(30))
        d = abs(y - cy)
        off = half if d <= r / 2 else half * (r - d) / (r / 2)
        return cx + side * off
    return edge_x


def port(s, px, yc, col):
    s.a(f'<rect x="{px - 8:.1f}" y="{yc - 10}" width="16" height="20" rx="3" fill="#fff" stroke="{col}" stroke-width="2.5"/>')


def wire(s, x1, y1, x2, y2):
    s.a(f'<line x1="{x1:.1f}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{MUTED}" stroke-width="1" stroke-dasharray="3 4"/>')


def actor(s, x, y, w, h, title, sub, note, col):
    s.a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#fff" stroke="{col}" stroke-width="2.5"/>')
    s.text(x + w / 2, y + 24, title, 12, INK, bold=True)
    for i, t in enumerate(sub):
        s.text(x + w / 2, y + 42 + i * 13, t, 10, MUTED)
    for i, t in enumerate(note):
        s.text(x + w / 2, y + h - 14 - (len(note) - 1 - i) * 13, t, 10, col, bold=True)


def legend(s, items, x, y):
    for t, col in items:
        s.a(f'<rect x="{x}" y="{y}" width="14" height="14" rx="3" fill="{col}"/>')
        s.text(x + 20, y + 12, t, 11, INK, "start")
        x += 20 + 6.3 * len(t) + 30


def federated():
    s = Svg(1100, 790, "A federated Health Information Exchange, the HIE version of XCA: a consumer asks once; the HIE matches the patient in its Master Patient Index, finds which EHRs hold records, scatters the request to each EHR's API and gathers one answer")
    s.text(550, 34, "Federated HIE: ask every EHR, gather one answer (Scatter-Gather)", 22, INK, bold=True)
    s.text(550, 57, "The HIE version of XCA. The data stays in each EHR; the HIE calls each EHR's API and combines the replies.", 12, MUTED)

    cx, cy, r = 470, 380, 250
    edge_x = edge(cx, cy, r)
    hexagon(s, cx, cy, r, GOV)
    s.text(cx, 186, "Health Information Exchange", 15, GOV, bold=True)
    s.text(cx, 202, "federated: no copy of the record", 11, MUTED)
    s.box(290, 246, 170, 60, "Master Patient Index", ["PMIR Patient Identity", "Registry: golden record"], PLAT)
    s.box(290, 456, 170, 60, "Record locator", ["which EHRs hold", "this patient"], PLAT)
    s.box(505, 325, 165, 110, "Scatter-Gather", ["ask each EHR in", "its own API, then", "aggregate one", "answer"], PLAT)
    s.arrow(375, 306, 375, 456, PLAT, 2)

    # patient identity in
    s.box(20, 150, 150, 70, "Patient Identity", ["Sources: PAS, PDS,", "GP registration"], EVT)
    y = 268
    px = edge_x(y, -1)
    port(s, px, y, EVT)
    s.arrow(170, 200, px - 8, y, EVT, 2.5)
    s.chip(250, 212, "ITI-8, PMIR ITI-93", EVT)
    wire(s, px + 8, y, 290, 276)

    # consumer
    actor(s, 20, 300, 150, 200, "Document and", ["Resource Consumer:", "clinician viewer,", "shared care record,", "apps"],
          ["asks once, for", "every organisation"], OPS)
    for msg, how, yc in (("MHD ITI-67/68", "documents", 360), ("IPA, QEDm", "resources", 440)):
        px = edge_x(yc, -1)
        port(s, px, yc, OPS)
        s.arrow(170, yc, px - 8, yc, OPS, 2.5, both=True)
        s.chip((170 + px - 8) / 2, yc - 14, msg, OPS)
        s.text((170 + px - 8) / 2, yc + 16, how, 10, OPS, bold=True)
        wire(s, px + 8, yc, 505, 380)

    # EHRs: each with its own API
    rx = edge_x(380, 1)
    ehrs = [("Trust A EHR", "MHD and IPA", "ITI-67/68, IPA", PIPE, 300, 170),
            ("Trust B EHR", "US supplier: US Core", "US Core", PIPE, 380, 380),
            ("GP practice", "GP Connect", "GP Connect", OPS, 460, 590)]
    for name, api, msg, col, py, ry in ehrs:
        bx, br = 975, 85
        hexagon(s, bx, ry, br, GOV, 2.5)
        ex = bx - br * math.cos(math.radians(30))
        port(s, rx, py, col)
        wire(s, 670, 380, rx - 8, py)
        port(s, ex, ry, col)
        s.text(bx + 6, ry - 18, name, 13, GOV, bold=True)
        s.text(bx + 6, ry, "EHR API", 10, INK, bold=True)
        s.text(bx + 6, ry + 16, api, 10, col, bold=True)
        s.arrow(rx + 8, py, ex - 8, ry, col, 3, both=True)
        s.chip((rx + 8 + ex - 8) / 2, (py + ry) / 2 - 14, msg, col)

    s.a(f'<rect x="60" y="690" width="980" height="44" rx="8" fill="{GOV}" fill-opacity="0.08" stroke="{GOV}" stroke-width="1.5"/>')
    s.text(550, 708, "Current data, held once, at its source; but every EHR must be online, fast, and matched to the patient", 12, INK, bold=True)
    s.text(550, 725, "Like XCA, with each EHR's API in place of a Responding Gateway: MHD and IPA, US Core, or GP Connect", 11, MUTED)
    legend(s, [("patient identity", EVT), ("consumer API", OPS), ("EHR API (FHIR)", PIPE), ("core", PLAT)], 330, 748)
    s.text(550, 782, "After IHE XCA and MHDS, HL7 Europe Health Data API, and Hohpe and Woolf, Enterprise Integration Patterns: Scatter-Gather", 10, MUTED)
    return s.svg()


def ccr():
    s = Svg(1000, 764, "A Centralised Clinical Repository, an evolution of the XDS Document Repository: data producers feed it with MDM_T02, XDS ITI-41, MHD ITI-65 or ITI-105, or FHIR RESTful writes (with a caution); consumers find and retrieve with XDS, MHD, IPA or QEDm")
    s.text(500, 34, "Centralised Clinical Repository: documents and resources", 22, INK, bold=True)
    s.text(500, 57, "An evolution of the XDS Document Repository: it holds structured resources as well as documents.", 12, MUTED)

    cx, cy, r = 500, 375, 245
    edge_x = edge(cx, cy, r)
    hexagon(s, cx, cy, r, GOV)
    s.text(cx, 196, "Centralised Clinical Repository", 15, GOV, bold=True)
    s.text(cx, 212, "a copy of the record, kept current", 11, MUTED)
    s.box(400, 236, 200, 60, "Registry and MPI", ["patients (PMIR); index of", "documents and resources"], PLAT)
    s.box(400, 331, 200, 60, "Document repository", ["documents, as in XDS"], PLAT)
    s.box(400, 426, 200, 60, "Clinical data store", ["FHIR resources: results,", "conditions, medications"], PLAT)

    # patient identity
    s.box(20, 160, 160, 66, "Patient Identity Source", ["PAS, PDS"], EVT)
    y = 262
    px = edge_x(y, -1)
    port(s, px, y, EVT)
    s.arrow(180, 200, px - 8, y, EVT, 2.5)
    s.chip(252, 222, "ITI-8, PMIR ITI-93", EVT)
    wire(s, px + 8, y, 400, 266)

    # data producer: one actor, four formats
    actor(s, 20, 280, 160, 320, "Data Producer", ["EPR, LIMS, RIS,", "GP system, apps"],
          ["one record,", "several formats;", "prefer event feeds"], DOC)
    feeds = [("HL7 v2 MDM_T02", "event feed (TIE)", 315, DOC, (400, 361), False),
             ("XDS ITI-41", "document feed", 390, DOC, (400, 361), False),
             ("MHD ITI-65/105", "document feed", 465, DOC, (400, 361), False),
             ("FHIR RESTful", "PUT, POST, PATCH: caution", 545, CMD, (400, 456), True)]
    for msg, how, yc, col, (tx, ty), dash in feeds:
        px = edge_x(yc, -1)
        port(s, px, yc, col)
        s.arrow(180, yc, px - 8, yc, col, 2.5, dash=dash)
        w = 10 + 6.2 * len(msg)
        c = max((180 + px - 8) / 2, 180 + w / 2 + 6)
        s.chip(c, yc - 14, msg, col)
        s.text(c, yc + 16, how, 10, col, bold=True)
        wire(s, px + 8, yc, tx, ty)
    wire(s, edge_x(315, -1) + 8, 315, 400, 456)

    # consumers
    actor(s, 840, 230, 140, 300, "Consumers", ["clinician viewer,", "EHRs, shared care", "record, apps"],
          ["one place to ask"], OPS)
    for msg, how, yc, box in (("XDS ITI-18/43", "documents (SOAP)", 280, 361),
                              ("MHD ITI-67/68", "documents (FHIR)", 370, 361),
                              ("IPA, QEDm", "resources: search, read", 460, 456)):
        px = edge_x(yc, 1)
        port(s, px, yc, OPS)
        s.arrow(px + 8, yc, 840, yc, OPS, 2.5, both=True)
        w = 10 + 6.2 * len(msg)
        c = min((px + 8 + 840) / 2, 840 - w / 2 - 6)
        s.chip(c, yc - 14, msg, OPS)
        s.text(c, yc + 16, how, 10, OPS, bold=True)
        wire(s, 600, box, px - 8, yc)

    s.text(100, 150, "Feeds in", 13, INK, bold=True)
    s.text(910, 216, "APIs out", 13, INK, bold=True)

    s.a(f'<rect x="40" y="636" width="920" height="44" rx="8" fill="{CMD}" fill-opacity="0.06" stroke="{CMD}" stroke-width="1.5"/>')
    s.text(500, 654, "Caution: RESTful writes are harder for a data producer than an event feed", 12, INK, bold=True)
    s.text(500, 671, "With an event feed the producer sends what happened; with REST it must keep the repository's copy of every resource right", 11, MUTED)
    legend(s, [("patient identity", EVT), ("event and document feeds", DOC), ("RESTful writes", CMD), ("APIs out", OPS), ("core", PLAT)], 190, 702)
    s.text(500, 748, "After Alistair Cockburn, Hexagonal Architecture; IHE XDS, MHD and QEDm; HL7 IPA", 10, MUTED)
    return s.svg()


if __name__ == "__main__":
    write(federated(), "hie_federated_hexagonal")
    write(ccr(), "hie_ccr_hexagonal")
