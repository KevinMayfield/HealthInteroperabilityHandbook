"""Generate the Chapter 17 diagrams:

- images/data_planes_divide.svg: the great divide of data. The operational plane moves data between
  systems as Command, Event and Document Messages (and APIs); data pipelines carry copies across to the
  analytical plane; FHIR profiles are the data contract, a Core Data Model across both planes.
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
    write(divide(), "data_planes_divide")
    write(domains(), "data_mesh_domains")
