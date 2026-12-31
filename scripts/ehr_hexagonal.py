"""Generate the Health Infrastructure Patterns diagrams for the EHR, part 1 of the Health Information Exchange pattern:

- images/ehr_secondary_hexagonal.svg: a secondary care EHR as a hexagonal architecture. Messages with the Trust
  Integration Engine on the left (ADT, ORM_O01/OML_O21 and MDM_T02 out; ORU_R01 in); APIs for data on the right
  (document exchange with MHD ITI-67 and ITI-68; resource access with IHE QEDm and HL7 IPA, or US Core).
- images/ehr_primary_hexagonal.svg: an NHS GP system. National interfaces on the left (registration to NHS England
  only; pathology results and documents in through MESH, NHS England specified; referrals through eRS; test orders
  through external order communications); GP Connect and IM1 APIs on the right.

After Alistair Cockburn, Hexagonal Architecture; HL7 Europe Health Data API; IHE MHD and QEDm; HL7 IPA.
Reuses the drawing helpers in data_mesh_planes.py. Run: python3 scripts/ehr_hexagonal.py
"""
import math

from data_mesh_planes import Svg, write, INK, MUTED, OPS, GOV, PLAT, PIPE, CMD, EVT, DOC


def draw(spec):
    s = Svg(1000, 764, spec["alt"])
    s.text(500, 34, spec["title"], 22, INK, bold=True)
    s.text(500, 57, spec["subtitle"], 12, MUTED)

    cx, cy, r = 500, 375, 245
    pts = [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in (30, 90, 150, 210, 270, 330)]
    s.a('<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts) +
        f'" fill="{GOV}" fill-opacity="0.06" stroke="{GOV}" stroke-width="3"/>')
    s.text(cx, 196, spec["core"], 15, GOV, bold=True)
    s.text(cx, 212, spec["core_sub"], 11, MUTED)
    for (t, sub), y in zip(spec["boxes"], (240, 335, 430)):
        s.box(400, y, 200, 60, t, sub, PLAT)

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
        s.a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#fff" stroke="{col}" stroke-width="2.5"/>')
        s.text(x + w / 2, y + 24, title, 12, INK, bold=True)
        for i, t in enumerate(sub):
            s.text(x + w / 2, y + 42 + i * 13, t, 10, MUTED)
        for i, t in enumerate(note):
            s.text(x + w / 2, y + h - 14 - (len(note) - 1 - i) * 13, t, 10, col, bold=True)

    la = spec["left_actor"]
    actor(20, la["top"], 160, la["bottom"] - la["top"], la["title"], la["sub"], la["note"], la["colour"])
    for msg, how, yc, col, out, box in spec["left"]:
        px = edge_x(yc, -1)
        port(px, yc, col)
        if out:
            s.arrow(px - 8, yc, 180, yc, col, 2.5)
        else:
            s.arrow(180, yc, px - 8, yc, col, 2.5)
        w = 10 + 6.2 * len(msg)
        c = max((180 + px - 8) / 2, 180 + w / 2 + 6)
        s.chip(c, yc - 14, msg, col)
        s.text(c, yc + 16, how, 10, col, bold=True)
        wire(px + 8, yc, 400, (240, 335, 430)[box] + 30)

    ra = spec["right_actor"]
    actor(840, ra["top"], 140, ra["bottom"] - ra["top"], ra["title"], ra["sub"], ra["note"], ra["colour"])
    for row in spec["right"]:
        msg, how, yc, col, box = row[:5]
        one_way = len(row) > 5 and row[5] == "out"
        px = edge_x(yc, 1)
        port(px, yc, col)
        s.arrow(px + 8, yc, 840, yc, col, 2.5, both=not one_way)
        w = 10 + 6.2 * len(msg)
        c = min((px + 8 + 840) / 2, 840 - w / 2 - 6)
        s.chip(c, yc - 14, msg, col)
        s.text(c, yc + 16, how, 10, col, bold=True)
        wire(600, (240, 335, 430)[box] + 30, px - 8, yc)

    s.text(100, la["top"] - 14, spec["left_head"], 13, INK, bold=True)
    s.text(910, ra["top"] - 14, spec["right_head"], 13, INK, bold=True)

    s.a(f'<rect x="40" y="636" width="920" height="44" rx="8" fill="{GOV}" fill-opacity="0.08" stroke="{GOV}" stroke-width="1.5"/>')
    s.text(500, 654, spec["band"][0], 12, INK, bold=True)
    s.text(500, 671, spec["band"][1], 11, MUTED)

    lx = spec.get("legend_x", 250)
    for t, col in spec["legend"]:
        s.a(f'<rect x="{lx}" y="702" width="14" height="14" rx="3" fill="{col}"/>')
        s.text(lx + 20, 714, t, 11, INK, "start")
        lx += 20 + 6.3 * len(t) + 30
    s.text(500, 748, spec["source"], 10, MUTED)
    return s.svg()


SECONDARY = {
    "alt": "A secondary care EHR as a hexagonal architecture: ADT, ORM_O01 or OML_O21 and MDM_T02 out to the Trust Integration Engine and ORU_R01 in; APIs for data: MHD ITI-67 and ITI-68 for documents, and IHE QEDm and HL7 IPA (or US Core) for resources",
    "title": "The EHR in secondary care: messages for workflow, APIs for data",
    "subtitle": "HL7 v2 messages with the Trust Integration Engine on one side; FHIR APIs that expose the record on the other.",
    "core": "EHR",
    "core_sub": "the patient record; often also the PAS",
    "boxes": [("Patients and encounters", ["PAS: admissions, transfers"]),
              ("Orders and results", ["order entry, results review"]),
              ("Documents", ["letters, discharge summaries"])],
    "left_actor": {"top": 250, "bottom": 560, "title": "TIE", "colour": OPS,
                   "sub": ["Trust Integration", "Engine (pattern 1):", "routes each message", "to the LIMS, RIS, EDMS"],
                   "note": ["actual interfaces", "vary by product"]},
    "left": [("ADT, PIX ITI-8", "out: patient events", 300, EVT, True, 0),
             ("ORM_O01, OML_O21", "out: orders", 380, CMD, True, 1),
             ("ORU_R01", "in: results", 460, DOC, False, 1),
             ("MDM_T02", "out: documents", 530, DOC, True, 2)],
    "right_actor": {"top": 230, "bottom": 540, "title": "API consumers", "colour": PIPE,
                    "sub": ["shared care record,", "other providers,", "apps, the HIE"],
                    "note": ["US EHRs: often", "US Core APIs"]},
    "right": [("MHD ITI-67", "documents: find", 280, PIPE, 2),
              ("MHD ITI-68", "documents: retrieve", 350, PIPE, 2),
              ("QEDm / IPA", "resources: search", 440, PIPE, 1),
              ("QEDm / IPA", "resources: read", 505, PIPE, 0)],
    "left_head": "Messages", "right_head": "APIs for data",
    "band": ("Messages move the workflow; APIs expose the record (HL7 Europe Health Data API)",
             "Document exchange: IHE MHD ITI-67 and ITI-68. Resource access: HL7 IPA and IHE QEDm, or US Core in US EHRs"),
    "legend": [("event", EVT), ("command", CMD), ("document", DOC), ("FHIR API", PIPE), ("core", PLAT)],
    "legend_x": 270,
    "source": "After Alistair Cockburn, Hexagonal Architecture; HL7 Europe Health Data API; IHE MHD and QEDm; HL7 IPA",
}

PRIMARY = {
    "alt": "An NHS GP system as a hexagonal architecture: registration to NHS England only; pathology results and documents in through MESH, NHS England specified; referrals out through eRS and test orders through external order communications; GP Connect and IM1 APIs for other care providers and apps",
    "title": "The GP system in NHS primary care: national interfaces",
    "subtitle": "The same shape as secondary care, but most interfaces are specified by NHS England, and a little bespoke.",
    "core": "GP system",
    "core_sub": "the patient record, provided as a service",
    "boxes": [("Registration and patients", ["the registered list"]),
              ("Referrals and orders", ["requests out"]),
              ("Results and documents", ["filed into the record"])],
    "left_actor": {"top": 250, "bottom": 590, "title": "National and local", "colour": OPS,
                   "sub": ["services: the Spine,", "MESH, eRS,", "order comms"],
                   "note": ["NHS England", "specified, not", "HL7 v2 ADT/ORU/MDM"]},
    "left": [("Registration", "NHS England only", 290, EVT, True, 0),
             ("eRS", "out: referrals", 360, CMD, True, 1),
             ("Order comms", "out: tests, external", 425, CMD, True, 1),
             ("Pathology, MESH", "in: results", 495, DOC, False, 2),
             ("Documents, MESH", "in: discharge, letters", 560, DOC, False, 2)],
    "right_actor": {"top": 230, "bottom": 560, "title": "API consumers", "colour": PIPE,
                    "sub": ["other care", "providers, shared", "care records, apps"],
                    "note": ["IM1 is each", "supplier's own API"]},
    "right": [("GP Connect", "Access Record", 275, PIPE, 0),
              ("GP Connect", "Access Document", 345, PIPE, 2),
              ("GP Connect", "Appointments", 415, PIPE, 1),
              ("IM1", "supplier APIs, paired", 500, PIPE, 0)],
    "left_head": "National interfaces", "right_head": "APIs for data",
    "band": ("Bespoke but national: NHS England specifies the interfaces, delivered through the Spine and MESH",
             "GP Connect is an NHS England FHIR API; IM1 pairs third-party products with each GP system supplier's own interface"),
    "legend": [("event", EVT), ("command", CMD), ("document", DOC), ("API", PIPE), ("core", PLAT)],
    "legend_x": 290,
    "source": "After Alistair Cockburn, Hexagonal Architecture; NHS England GP Connect, IM1, eRS and MESH",
}


if __name__ == "__main__":
    write(draw(SECONDARY), "ehr_secondary_hexagonal")
    write(draw(PRIMARY), "ehr_primary_hexagonal")
