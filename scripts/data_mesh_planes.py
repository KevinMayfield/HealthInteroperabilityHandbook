"""Generate the Chapter 19 diagrams:

- images/data_planes_overview.svg: the two planes at a glance: users and interfaces of each; FHIR REST alongside
  SQL when the analytical store is FHIR based; REST writes inside a system, events between systems.
- images/sql_and_fhir_rest.svg: the gist: SQL and FHIR REST reading the same FHIR-based store; events, not REST
  writes, between systems.
- images/operational_data_lake_simple.svg: the gist: events feed one FHIR repository straddling the divide;
  clinicians use FHIR REST, analysts SQL.
- images/operational_data_lake.svg: before, an overnight ETL loads a lake in the analytical plane; after, the
  network's events feed a FHIR repository that straddles the divide and serves both planes.
- images/data_planes_divide.svg: the great divide of data. The operational plane moves data between
  systems as Command, Event and Document Messages (and APIs); data pipelines carry copies across to the
  analytical plane; FHIR profiles are the data contract, a Core Data Model across both planes.
- images/data_model_layers.svg: conceptual, logical and physical models for NHS England (DAPB4121), the EU
  (EHDS) and NW Genomics (reusing the EHDS logical models), with openEHR straddling the logical and physical layers.
- images/data_mesh_domains.svg: the four data mesh principles on the railway. Each domain owns its
  systems and publishes data products to a contract, on a shared self-serve platform, under federated
  computational governance.

After Zhamak Dehghani, Data Mesh Principles and Logical Architecture (martinfowler.com, 2020).
"""

INK, MUTED = "#1d2b36", "#55636e"
OPS, ANA, PIPE, GOV, PLAT = "#0072ce", "#7c2855", "#ed8b00", "#007f3b", "#4a535c"
CMD, EVT, DOC = "#d5281b", "#7c4dbe", "#00857a"


class Svg:
    def __init__(self, w, h, title):
        self.o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" font-family="Helvetica, Arial, sans-serif">',
                  f'<title>{title}</title>', f'<rect width="{w}" height="{h}" fill="#fff"/>']
        self.w, self.h = w, h

    def a(self, s):
        self.o.append(s)

    def text(self, x, y, t, size=12, colour=INK, anchor="middle", bold=False):
        b = ' font-weight="bold"' if bold else ""
        self.a(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="{colour}"{b}>{t}</text>')

    def box(self, x, y, w, h, title, sub=None, colour=OPS, fill="#fff", dash=False):
        d = ' stroke-dasharray="6 4"' if dash else ""
        self.a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="{colour}" stroke-width="2.5"{d}/>')
        lines = sub if isinstance(sub, list) else ([sub] if sub else [])
        ty = y + h / 2 + 4 - 7 * len(lines)
        self.text(x + w / 2, ty, title, 12, INK, bold=True)
        for i, s in enumerate(lines):
            self.text(x + w / 2, ty + 16 + i * 13, s, 10, MUTED)

    def plane(self, x, y, w, h, colour, title, sub):
        self.a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{colour}" fill-opacity="0.06" stroke="{colour}" stroke-width="2"/>')
        self.text(x + 16, y + 24, title, 15, colour, "start", True)
        self.text(x + 16, y + 42, sub, 11, MUTED, "start")

    def arrow(self, x1, y1, x2, y2, colour, width=2.5, dash=False, both=False):
        d = ' stroke-dasharray="7 5"' if dash else ""
        import math
        ang = math.atan2(y2 - y1, x2 - x1)
        ex, ey = x2 - 9 * math.cos(ang), y2 - 9 * math.sin(ang)
        sx, sy = (x1 + 9 * math.cos(ang), y1 + 9 * math.sin(ang)) if both else (x1, y1)
        self.a(f'<line x1="{sx:.1f}" y1="{sy:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="{colour}" stroke-width="{width}"{d}/>')

        def head(px, py, a_):
            p1 = (px - 11 * math.cos(a_ - 0.45), py - 11 * math.sin(a_ - 0.45))
            p2 = (px - 11 * math.cos(a_ + 0.45), py - 11 * math.sin(a_ + 0.45))
            self.a(f'<path d="M{px:.1f} {py:.1f} L{p1[0]:.1f} {p1[1]:.1f} L{p2[0]:.1f} {p2[1]:.1f} z" fill="{colour}"/>')
        head(x2, y2, ang)
        if both:
            head(x1, y1, ang + math.pi)

    def chip(self, x, y, t, colour):
        w = 10 + 6.2 * len(t)
        self.a(f'<rect x="{x - w / 2:.1f}" y="{y - 11}" width="{w:.1f}" height="20" rx="10" fill="{colour}"/>')
        self.text(x, y + 3, t, 10, "#fff", bold=True)

    def svg(self):
        return "\n".join(self.o + ["</svg>"])


def divide():
    s = Svg(1000, 720, "The great divide of data: messages in the operational plane, data pipelines to the analytical plane, and FHIR profiles as the data contract across both")
    s.text(500, 34, "The great divide: two planes, two ways of moving data", 22, INK, bold=True)
    s.text(500, 57, "Between operational systems, data moves as messages. From the operational plane to the analytical plane, it moves through data pipelines.", 12, MUTED)

    # operational plane
    s.plane(30, 78, 850, 300, OPS, "Operational plane: software engineering",
            "Systems that run care, holding current state. Data moves as it happens, system to system.")
    s.box(50, 160, 170, 64, "NHS Trust", ["EPR, PAS, Trust", "integration engine"], OPS)
    s.box(370, 160, 170, 64, "ROX", ["routes, translates,", "enriches"], OPS)
    s.box(690, 160, 170, 64, "Laboratory", ["LIMS, analysers,", "pipelines"], OPS)
    s.box(370, 290, 170, 60, "Shared care record", ["FHIR repository"], OPS)
    s.arrow(220, 176, 370, 176, CMD); s.arrow(540, 176, 690, 176, CMD)
    s.chip(295, 166, "Command: OML_O21", CMD)
    s.chip(615, 166, "Command: OML_O21", CMD)
    s.arrow(690, 196, 540, 196, EVT); s.arrow(370, 196, 220, 196, EVT)
    s.chip(615, 214, "Event: OSU_O51", EVT)
    s.chip(295, 214, "Event: OSU_O51", EVT)
    s.arrow(455, 224, 455, 290, DOC)
    s.chip(455, 258, "Document: ORU_R01, MDM", DOC)
    s.arrow(180, 224, 365, 310, EVT)
    s.chip(230, 280, "Event: ADT^A01", EVT)
    s.arrow(545, 310, 730, 224, OPS, dash=True, both=True)
    s.chip(690, 280, "API: FHIR REST, MHD", OPS)
    s.text(455, 140, "Command, Event and Document Messages, and APIs", 11, OPS)

    # the divide
    s.a(f'<line x1="30" y1="420" x2="880" y2="420" stroke="{MUTED}" stroke-width="1.5" stroke-dasharray="3 5"/>')
    s.a('<rect x="215" y="408" width="170" height="24" fill="#fff"/>')
    s.text(300, 425, "the great divide", 13, MUTED, bold=True)

    for x, y0, lab in [(135, 378, "data pipeline: ETL"), (455, 350, "data pipeline: events"), (775, 378, "data pipeline: ETL")]:
        s.arrow(x, y0, x, 476, PIPE, 3)
        s.chip(x, 452, lab, PIPE)

    # analytical plane
    s.plane(30, 476, 850, 170, ANA, "Analytical plane: data engineering",
            "Copies of the facts, over time: aggregated, joined and modelled for analysis and research.")
    for k, (t, sub) in enumerate([("Federated Data Platform", ["FDP CDM, per Trust", "or ICB"]), ("Warehouses, lakes", ["Trust and ICS", "analytics"]),
                                  ("Registries", ["NDRS, national", "returns"]), ("Research", ["OMOP, trusted research", "environments"])]):
        s.box(50 + k * 205, 550, 190, 70, t, sub, ANA)

    # the contract across both planes
    s.a(f'<rect x="895" y="78" width="80" height="568" rx="12" fill="{GOV}" fill-opacity="0.10" stroke="{GOV}" stroke-width="2.5"/>')
    for k, line in enumerate(["Data", "contract", "", "FHIR", "profiles", "", "one Core", "Data Model", "across both", "planes"]):
        s.text(935, 300 + k * 17, line, 12 if k < 2 else 11, GOV, bold=(k < 2 or k in (6, 7)))
    for y in (192, 585):
        s.a(f'<line x1="880" y1="{y}" x2="895" y2="{y}" stroke="{GOV}" stroke-width="2.5"/>')

    s.text(500, 678, "Messages are built for one journey, to a receiver that must act on them. Pipelines copy the facts for people who analyse them later.", 12, INK, bold=True)
    s.text(500, 700, "The same FHIR profiles describe the data on both sides: identifiers and codes keep their meaning as they cross the divide.", 11, MUTED)
    return s.svg()


def domains():
    s = Svg(1000, 690, "Data mesh on the railway: domains own their data and publish data products to contracts, on a self-serve platform, under federated computational governance")
    s.text(500, 34, "Data mesh on the railway: four principles", 22, INK, bold=True)
    s.text(500, 57, "Domains follow IHE\u2019s split, not organisations: one NHS Trust has systems in all three. Each domain publishes products to a contract.", 12, MUTED)

    # governance bar
    s.a(f'<rect x="30" y="78" width="940" height="62" rx="10" fill="{GOV}" fill-opacity="0.08" stroke="{GOV}" stroke-width="2"/>')
    s.text(48, 101, "4. Federated computational governance", 14, GOV, "start", True)
    s.text(48, 122, "National: UK Core, NHS Data Dictionary, SNOMED CT, LOINC, dm+d, Genomic Test Directory  ·  Regional: NW Genomics and Interweave IGs  ·  checked by validation", 11, INK, "start")

    # domains, split as IHE splits them, not by organisation
    cols = [(40, "Laboratory", "IHE PaLM", ["LIMS, analysers", "Trust laboratories, GLHs"], ["Orders, results (LTW)", "Specimens, reports"]),
            (360, "Imaging", "IHE Radiology", ["RIS, PACS", "Trust imaging departments"], ["Orders (OMG_O19)", "Reports, images (NIR)"]),
            (680, "Care coordination", "IHE PCC, ITI", ["EPR, PAS (secondary care)", "GP systems (primary care)"], ["Encounters (ADT), referrals", "GP record, care plans"])]
    for x, name, ihe, systems, products in cols:
        s.a(f'<rect x="{x}" y="165" width="280" height="250" rx="12" fill="{OPS}" fill-opacity="0.05" stroke="{OPS}" stroke-width="2"/>')
        s.text(x + 14, 188, f"1. Domain: {name}", 13, OPS, "start", True)
        s.text(x + 266, 188, ihe, 10, MUTED, "end")
        s.box(x + 20, 198, 240, 62, "Operational systems", systems, OPS)
        s.a(f'<rect x="{x + 20}" y="282" width="240" height="114" rx="8" fill="#fff" stroke="{PIPE}" stroke-width="2.5"/>')
        s.text(x + 140, 302, "2. Data products", 12, INK, bold=True)
        for i, p in enumerate(products):
            s.text(x + 140, 322 + i * 16, p, 10, MUTED)
        s.chip(x + 140, 374, "contract: published profile", PIPE)
        s.arrow(x + 140, 260, x + 140, 282, OPS, 2)
    # exchanges between domains
    s.arrow(320, 340, 380, 340, OPS, 2, both=True)
    s.arrow(640, 340, 700, 340, OPS, 2, both=True)

    # consumers
    s.a(f'<rect x="200" y="440" width="600" height="70" rx="10" fill="{ANA}" fill-opacity="0.06" stroke="{ANA}" stroke-width="2"/>')
    s.text(500, 466, "Consumers: other domains, FDP, warehouses, registries, research (OMOP)", 12, ANA, bold=True)
    s.text(500, 486, "read the same products through events and APIs, rather than a bespoke extract from each source", 11, MUTED)
    for x in (180, 500, 820):
        s.arrow(x, 396, x if x == 500 else (300 if x < 500 else 700), 440, PIPE, 2, dash=True)

    # platform bar
    s.a(f'<rect x="30" y="535" width="940" height="92" rx="10" fill="{PLAT}" fill-opacity="0.07" stroke="{PLAT}" stroke-width="2"/>')
    s.text(48, 558, "3. Self-serve data platform", 14, PLAT, "start", True)
    items = [("Integration engines", "ROX, TIEs: move data"), ("FHIR repositories", "store and serve"),
             ("Terminology services", "translate codes"), ("IG toolchain", "SUSHI, IG Publisher"), ("Validators", "check the contract"),
             ("MESH, MNS", "national services")]
    for i, (t, sub) in enumerate(items):
        x = 48 + i * 153
        s.box(x, 568, 143, 48, t, sub, PLAT)

    s.text(500, 662, "The Implementation Guides are the contracts and the rules (2 and 4), not the platform: the platform is what lets a domain meet them.", 12, INK, bold=True)
    s.text(500, 682, "After Zhamak Dehghani, Data Mesh Principles and Logical Architecture (martinfowler.com, 2020)", 10, MUTED)
    return s.svg()


def layers():
    s = Svg(1000, 700, "Layered models: conceptual, logical and physical, for NHS England (DAPB4121), the EU (EHDS) and NW Genomics; one logical model, physical models in both planes")
    s.text(500, 34, "Layered models: one logical model, several physical models", 22, INK, bold=True)
    s.text(500, 57, "After the layers of NHS England\u2019s DAPB4121. Keep the logical layer separate, and each technology or plane gets its own physical model.", 12, MUTED)
    LAY = [("Conceptual", "the things and how they relate", "#4a535c", 100, 90),
           ("Logical", "data items, definitions, identifiers, codes", GOV, 210, 120),
           ("Physical", "the model in a technology", OPS, 350, 210)]
    cols = [("NHS England", "DAPB4121", 230),
            ("EU", "EHDS", 470),
            ("NW Genomics", "Chapter 7", 710)]
    # layer bands
    for name, sub, colour, y, h in LAY:
        s.a(f'<rect x="30" y="{y}" width="940" height="{h}" rx="10" fill="{colour}" fill-opacity="0.06" stroke="{colour}" stroke-width="2"/>')
        s.text(46, y + 24, name, 15, colour, "start", True)
        s.text(46, y + 42, sub, 10, MUTED, "start")
    for name, sub, x in cols:
        s.text(x + 110, 88, f"{name} ({sub})", 13, INK, bold=True)
    cells = {
        (0, 0): ("NHS conceptual model", []), (0, 1): ("EHDS priority categories", ["patient summary, laboratory,", "imaging, discharge, ePrescription"]),
        (0, 2): ("The five wagons", ["patient, encounter, order,", "specimen, report"]),
        (1, 0): ("NHS logical model", ["the Canonical Data Model:", "FDP and NHS logical models merged"]),
        (1, 1): ("EHDS logical models", ["one per priority category"]),
        (1, 2): ("Reused, not reinvented", ["EHDS logical models, NHS Data", "Dictionary; NW adds genomic ones"]),
    }
    for (r, c), (t, sub) in cells.items():
        x = cols[c][2]; y = LAY[r][3] + 12; h = LAY[r][4] - 24
        colour = LAY[r][2]
        s.box(x, y, 220, h, t, sub, colour)
    # physical: split into operational and analytical planes
    py = 362
    s.box(230, py, 220, 76, "Data products", ["FDP CDM objects"], ANA)
    s.box(470, py, 220, 76, "HL7 Europe Base and Core", ["and domain guides, such as the", "Laboratory Report (FHIR)"], OPS)
    s.box(710, py, 125, 76, "NW Genomics", ["FHIR IG, on HL7", "Europe Base and Core"], OPS)
    s.box(845, py, 85, 76, "HL7 v2.5.1", ["segments"], OPS)
    s.box(470, 452, 220, 92, "Operational plane", ["messages and APIs between systems:", "FHIR profiles, HL7 v2 segments"], OPS, fill="#f3f8fd", dash=True)
    s.box(230, 452, 220, 92, "Analytical plane", ["data products, warehouses,", "OMOP tables"], ANA, fill="#f8f2f5", dash=True)
    s.box(710, 452, 220, 92, "Both planes", ["the same profiles can be the target", "of an analytical pipeline"], GOV, fill="#f1f8f4", dash=True)
    # arrows down
    for c in range(3):
        x = cols[c][2] + 110
        s.arrow(x, 178, x, 222, MUTED, 2)
        if c < 2:
            s.arrow(x, 318, x, 362, MUTED, 2)
    s.arrow(820, 318, 772, 362, MUTED, 2); s.arrow(820, 318, 887, 362, MUTED, 2)
    # reuse across columns: EHDS logical -> NW logical; EU physical -> NW physical
    s.arrow(690, 270, 710, 270, GOV, 2.5)
    s.arrow(690, 400, 710, 400, OPS, 2.5)
    # openEHR straddle note
    s.a(f'<rect x="30" y="580" width="940" height="56" rx="10" fill="#fff" stroke="{EVT}" stroke-width="2" stroke-dasharray="6 4"/>')
    s.text(46, 602, "openEHR", 13, EVT, "start", True)
    s.text(120, 602, "can be the logical model for clinical content (archetypes and templates), but straddles the logical and physical layers:", 11, INK, "start")
    s.text(120, 620, "in an openEHR system the template is also the physical model. Identifiers, workflow and events come from HL7 v2, IHE and the NHS Data Dictionary.", 11, INK, "start")
    s.text(500, 668, "A region reuses the logical model and contributes the physical model and the contract: the NW IG builds on HL7 Europe Base and Core.", 12, INK, bold=True)
    s.text(500, 688, "Source: NHS England DAPB4121 Canonical Data Model, layers of CDM; HL7 Europe Base and Core FHIR IG 2.0.1", 10, MUTED)
    return s.svg()


def overview():
    s = Svg(1000, 640, "The two planes at a glance: applications and events in the operational plane, data pipelines across, and SQL alongside FHIR REST in the analytical plane")
    s.text(500, 34, "The two planes at a glance: who uses each, and how", 22, INK, bold=True)
    s.text(500, 57, "After Dehghani\u2019s great divide. When the analytical store is FHIR based, FHIR REST works alongside SQL.", 12, MUTED)
    s.a('<g transform="translate(0,40)">')
    # planes side by side
    s.plane(30, 78, 400, 420, OPS, "Operational plane", "running care: current state")
    s.plane(570, 78, 400, 420, ANA, "Analytical plane", "facts over time: analysis and research")
    # operational contents
    s.box(60, 140, 160, 70, "Applications", ["clinician apps, portals,", "order entry"], OPS)
    s.box(250, 140, 160, 70, "Systems of record", ["EPR, LIMS, RIS,", "GP systems"], OPS)
    s.arrow(220, 175, 250, 175, OPS, 2.5, both=True)
    s.chip(235, 230, "FHIR REST: read, search", OPS)
    s.box(250, 270, 160, 64, "Other systems", ["Trusts, laboratories,", "national services"], OPS)
    s.arrow(330, 210, 330, 270, EVT, 2.5, both=True)
    s.chip(330, 252, "events and messages", EVT)
    s.box(60, 270, 160, 64, "Inside one system", ["its own components"], OPS, dash=True)
    s.chip(140, 352, "REST writes: PUT, POST, PATCH", MUTED)
    s.text(230, 392, "Between systems, state changes travel as events.", 11, INK, bold=True)
    s.text(230, 408, "REST writes belong inside a system,", 11, MUTED)
    s.text(230, 424, "and FHIR REST reads serve applications.", 11, MUTED)
    s.text(230, 470, "Users: clinicians, application teams", 11, OPS, bold=True)
    # pipeline across
    s.arrow(430, 240, 570, 240, PIPE, 4)
    s.chip(500, 222, "data pipelines", PIPE)
    s.text(500, 262, "ETL, or events", 10, MUTED)
    s.text(500, 276, "and Bulk export", 10, MUTED)
    # analytical contents
    s.box(600, 140, 340, 80, "Analytical store", ["warehouse, lake, FDP, OMOP, or a FHIR repository", "such as the Genomic Clinical Repository"], ANA)
    s.box(600, 270, 160, 70, "SQL", ["data analysts, BI;", "SQL on FHIR views"], ANA)
    s.box(780, 270, 160, 70, "FHIR REST", ["search, read, Bulk", "export ($export)"], ANA)
    s.arrow(680, 220, 680, 270, ANA, 2.5, both=True)
    s.arrow(860, 220, 860, 270, ANA, 2.5, both=True)
    s.text(770, 372, "If the store is FHIR based, both work on the", 11, INK, bold=True)
    s.text(770, 388, "same data: SQL for analysts, FHIR REST for", 11, INK, bold=True)
    s.text(770, 404, "data scientists and for applications.", 11, INK, bold=True)
    s.text(770, 470, "Users: analysts, data scientists, researchers", 11, ANA, bold=True)
    # REST across: applications also read the FHIR repository
    s.a(f'<path d="M205 140 C 205 40, 860 40, 860 136" fill="none" stroke="{OPS}" stroke-width="2" stroke-dasharray="6 5"/>')
    s.a(f'<path d="M854 128 L860 138 L866 128" fill="none" stroke="{OPS}" stroke-width="2"/>')
    s.a('<rect x="300" y="44" width="400" height="34" fill="#fff"/>')
    s.text(500, 58, "applications read a FHIR repository too: fed by real-time", 10, OPS, bold=True)
    s.text(500, 72, "events, it becomes an operational data lake", 10, OPS, bold=True)
    s.text(500, 540, "The same FHIR API can serve both planes: reads and searches for applications and data scientists,", 12, INK, bold=True)
    s.text(500, 560, "while state changes between systems stay as events, and analysts keep SQL.", 12, INK, bold=True)
    s.text(500, 585, "After Zhamak Dehghani, Data Mesh Principles and Logical Architecture (martinfowler.com, 2020)", 10, MUTED)
    s.a('</g>')
    return s.svg()


def lake():
    s = Svg(1000, 620, "Operational data lake: before, an overnight ETL loads a lake in the analytical plane; after, real-time events feed a FHIR repository that serves both planes")
    s.text(500, 34, "The operational data lake: the lake moves across the divide", 22, INK, bold=True)
    s.text(500, 57, "When a FHIR repository is fed by the network\u2019s events as they happen, it is current enough to use for care.", 12, MUTED)

    def half(x0, title, colour):
        s.text(x0 + 225, 92, title, 15, colour, bold=True)
        s.a(f'<rect x="{x0}" y="104" width="450" height="190" rx="10" fill="{OPS}" fill-opacity="0.06" stroke="{OPS}" stroke-width="2"/>')
        s.text(x0 + 12, 122, "Operational plane", 12, OPS, "start", True)
        s.a(f'<rect x="{x0}" y="334" width="450" height="190" rx="10" fill="{ANA}" fill-opacity="0.06" stroke="{ANA}" stroke-width="2"/>')
        s.text(x0 + 12, 518, "Analytical plane", 12, ANA, "start", True)
        s.a(f'<line x1="{x0}" y1="314" x2="{x0 + 450}" y2="314" stroke="{MUTED}" stroke-width="1.5" stroke-dasharray="3 5"/>')

    # before
    half(30, "Before: a lake loaded overnight", ANA)
    s.box(50, 140, 130, 60, "Systems", ["EPR, LIMS"], OPS)
    s.box(300, 140, 160, 60, "Applications", ["clinicians"], OPS)
    s.arrow(180, 170, 300, 170, EVT, 2.5, both=True)
    s.chip(240, 152, "events", EVT)
    s.box(130, 380, 220, 66, "Data lake", ["loaded overnight;", "a day behind"], ANA)
    s.arrow(115, 200, 180, 380, PIPE, 3)
    s.chip(128, 262, "overnight ETL", PIPE)
    s.box(330, 460, 130, 44, "Analysts", ["SQL"], ANA)
    s.arrow(300, 446, 345, 460, ANA, 2)
    s.text(395, 240, "clinicians can't", 10, MUTED)
    s.text(395, 254, "use the lake:", 10, MUTED)
    s.text(395, 268, "it is too late", 10, MUTED)

    # after
    half(520, "After: an operational data lake", OPS)
    s.box(540, 140, 130, 60, "Systems", ["EPR, LIMS"], OPS)
    s.box(810, 140, 140, 60, "Applications", ["clinicians"], OPS)
    s.arrow(670, 170, 810, 170, EVT, 2.5, both=True)
    s.chip(740, 152, "events", EVT)
    # repository straddling the divide
    s.a(f'<rect x="640" y="236" width="220" height="156" rx="10" fill="#fff" stroke="{GOV}" stroke-width="3"/>')
    s.text(750, 262, "FHIR repository", 13, INK, bold=True)
    s.text(750, 280, "the operational data lake", 10, MUTED)
    s.text(750, 300, "fed by events as they happen;", 10, MUTED)
    s.text(750, 314, "one contract (FHIR profiles)", 10, MUTED)
    s.text(750, 344, "e.g. the Genomic Clinical", 10, MUTED)
    s.text(750, 358, "Repository", 10, MUTED)
    s.arrow(605, 200, 660, 236, EVT, 3)
    s.chip(600, 222, "event stream", EVT)
    s.arrow(860, 250, 880, 200, OPS, 2.5, both=True)
    s.chip(915, 226, "FHIR REST", OPS)
    s.box(560, 450, 150, 54, "Analysts", ["SQL, SQL on FHIR"], ANA)
    s.box(790, 450, 160, 54, "Data scientists", ["FHIR search, $export"], ANA)
    s.arrow(690, 392, 640, 450, ANA, 2, both=True)
    s.arrow(820, 392, 870, 450, ANA, 2, both=True)

    s.text(500, 562, "The divide doesn\u2019t disappear, but the pipeline across it becomes the event stream itself,", 12, INK, bold=True)
    s.text(500, 582, "and one store, to one contract, serves care now and analysis later.", 12, INK, bold=True)
    s.text(500, 606, "Illustrative", 10, MUTED)
    return s.svg()


def sql_rest():
    s = Svg(1000, 420, "SQL and FHIR REST on the same FHIR-based store: analysts use SQL, data scientists and applications use FHIR REST; between systems, changes travel as events")
    s.text(500, 34, "SQL and FHIR REST, side by side", 22, INK, bold=True)
    s.text(500, 57, "When the store is FHIR based, both read the same data.", 12, MUTED)
    s.a(f'<rect x="370" y="110" width="260" height="120" rx="14" fill="#fff" stroke="{GOV}" stroke-width="3"/>')
    s.text(500, 160, "FHIR-based store", 16, INK, bold=True)
    s.text(500, 182, "one contract: FHIR profiles", 11, MUTED)
    s.box(60, 130, 190, 80, "Analysts", ["reports, BI"], ANA)
    s.box(750, 130, 190, 80, "Data scientists", ["and applications"], OPS)
    s.arrow(250, 170, 370, 170, ANA, 3, both=True)
    s.chip(310, 150, "SQL", ANA)
    s.text(310, 196, "SQL on FHIR views", 10, MUTED)
    s.arrow(750, 170, 630, 170, OPS, 3, both=True)
    s.chip(690, 150, "FHIR REST", OPS)
    s.text(690, 196, "search, read, $export", 10, MUTED)
    # writes
    s.box(230, 290, 200, 60, "System A", [], OPS)
    s.box(570, 290, 200, 60, "System B", [], OPS)
    s.arrow(430, 320, 570, 320, EVT, 3)
    s.chip(500, 302, "event", EVT)
    s.text(500, 384, "Reading: SQL or FHIR REST. Changing state between systems: an event, not a REST write.", 12, INK, bold=True)
    s.text(500, 406, "Illustrative", 10, MUTED)
    return s.svg()


def lake_simple():
    s = Svg(1000, 440, "Operational data lake, the gist: events feed a FHIR repository that straddles the divide; clinicians read it now, analysts read it later")
    s.text(500, 34, "The operational data lake, in one picture", 22, INK, bold=True)
    s.text(500, 57, "Fed by events as they happen, one FHIR repository serves both planes.", 12, MUTED)
    s.a(f'<rect x="30" y="80" width="940" height="130" rx="10" fill="{OPS}" fill-opacity="0.06" stroke="{OPS}" stroke-width="2"/>')
    s.text(46, 102, "Operational plane", 13, OPS, "start", True)
    s.a(f'<rect x="30" y="250" width="940" height="130" rx="10" fill="{ANA}" fill-opacity="0.06" stroke="{ANA}" stroke-width="2"/>')
    s.text(46, 370, "Analytical plane", 13, ANA, "start", True)
    s.box(70, 120, 180, 64, "The network", ["events as they happen"], OPS)
    s.a(f'<rect x="400" y="140" width="200" height="180" rx="14" fill="#fff" stroke="{GOV}" stroke-width="3"/>')
    s.text(500, 222, "FHIR repository", 16, INK, bold=True)
    s.text(500, 244, "one contract", 11, MUTED)
    s.arrow(250, 160, 400, 180, EVT, 3.5)
    s.chip(325, 148, "events", EVT)
    s.box(750, 120, 180, 64, "Clinicians", ["care now"], OPS)
    s.box(750, 290, 180, 64, "Analysts", ["analysis later"], ANA)
    s.arrow(600, 165, 750, 152, OPS, 3, both=True)
    s.chip(675, 140, "FHIR REST", OPS)
    s.arrow(600, 295, 750, 322, ANA, 3, both=True)
    s.chip(675, 288, "SQL", ANA)
    s.text(500, 410, "No overnight load: the event stream is the pipeline.", 12, INK, bold=True)
    s.text(500, 430, "Illustrative", 10, MUTED)
    return s.svg()


def write(svg_text, name):
    """Write images/<name>.svg and, if rsvg-convert is installed, a 1600px wide PNG beside it."""
    import os, shutil, subprocess
    images = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "images")
    svg = os.path.join(images, name + ".svg")
    with open(svg, "w") as f:
        f.write(svg_text)
    print("wrote", svg)
    if shutil.which("rsvg-convert"):
        png = os.path.join(images, name + ".png")
        subprocess.run(["rsvg-convert", "-w", "1600", svg, "-o", png], check=True)
        print("wrote", png)


if __name__ == "__main__":
    write(overview(), "data_planes_overview")
    write(divide(), "data_planes_divide")
    write(lake_simple(), "operational_data_lake_simple")
    write(lake(), "operational_data_lake")
    write(sql_rest(), "sql_and_fhir_rest")
    write(domains(), "data_mesh_domains")
    write(layers(), "data_model_layers")
