"""Generate images/interop_together.svg for the handbook introduction (00-Introduction.md): the three patterns working
together, with openEHR and FHIR profiles as the data contracts for every exchange.

- Systems of record (EHR, LIMS, RIS) each keep their own model.
- Pipes and filters (a queue and an integration engine) carry the event and document messages, the work.
- Topics (publish-subscribe) announce events to whoever has subscribed.
- APIs (FHIR RESTful, IHE XDS and MHD) share data where it is held.
- The data contracts sit across all three: openEHR archetypes and templates say what the data means, FHIR profiles say
  how each exchange carries it. Every message, event and resource conforms to one.
- The Composition (a shared care record, the Single Patient Record) is assembled from the exchanges, not sent instead
  of them."""

INK, MUTED = "#1d2b36", "#55636e"
PIPE, TOPIC, API = "#0072ce", "#7c2855", "#009639"
CONTRACT, COMP = "#ed8b00", "#00a499"

o = []
a = o.append
W, H = 1000, 720
a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif">')
a('<title>Bringing it together: pipes and filters, topics and APIs, with openEHR and FHIR profiles as the data contracts</title>')
a('<defs>')
for name, colour in (("ink", INK), ("pipe", PIPE), ("topic", TOPIC), ("api", API), ("comp", COMP), ("contract", CONTRACT)):
    a(f'<marker id="arr-{name}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
      f'<path d="M0 0 L10 5 L0 10 z" fill="{colour}"/></marker>')
a('</defs>')
a(f'<rect width="{W}" height="{H}" fill="#fff"/>')
a(f'<text x="{W/2}" y="36" text-anchor="middle" font-size="22" font-weight="bold" fill="{INK}">Bringing it together</text>')
a(f'<text x="{W/2}" y="60" text-anchor="middle" font-size="13" fill="{MUTED}">Three kinds of exchange, one set of data contracts; each system keeps its own model, and the Composition is assembled last</text>')

XL, XM, XR = 140, 500, 860           # columns: systems of record, exchanges, receivers
R1, R2, R3 = 260, 390, 520            # rows: pipes and filters, topics, APIs
SP1, SP2 = 320, 722                   # contract spines, between the columns


def text(x, y, t, size=11, colour=INK, weight="normal", anchor="middle", italic=False):
    st = ' font-style="italic"' if italic else ""
    a(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{colour}"{st}>{t}</text>')


def box(cx, cy, w, h, title, subs, colour, fill="#fff"):
    a(f'<rect x="{cx-w/2}" y="{cy-h/2}" width="{w}" height="{h}" rx="10" fill="{fill}" stroke="{colour}" stroke-width="3"/>')
    y0 = cy - 6 * len(subs)
    text(cx, y0, title, 15, INK, "bold")
    for i, s in enumerate(subs):
        text(cx, y0 + 17 + i * 15, s, 11, MUTED)


def arrow(x1, y1, x2, y2, colour, marker, width=3, dash=None):
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    a(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{colour}" stroke-width="{width}" marker-end="url(#arr-{marker})"{ds}/>')


def pill(cx, cy, label):
    w = 7 * len(label) + 18
    a(f'<rect x="{cx-w/2}" y="{cy-11}" width="{w}" height="22" rx="11" fill="#fff8ee" stroke="{CONTRACT}" stroke-width="2"/>')
    text(cx, cy + 4, label, 11, INK)


# --- the data contracts, across every exchange
a(f'<rect x="200" y="82" width="600" height="76" rx="12" fill="#fff8ee" stroke="{CONTRACT}" stroke-width="3"/>')
text(W / 2, 106, "Data contracts", 15, INK, "bold")
text(W / 2, 125, "openEHR archetypes and templates: what the data means", 12, INK)
text(W / 2, 143, "FHIR profiles (and HL7 v2 conformance): how each exchange carries it", 12, INK)
for x in (SP1, SP2):
    a(f'<line x1="{x}" y1="160" x2="{x}" y2="{R3+30}" stroke="{CONTRACT}" stroke-width="2" stroke-dasharray="5 4"/>')

# --- systems of record
box(XL, (R1 + R3) / 2, 180, R3 - R1 + 70, "Systems of record", [], INK)
for i, (n, s) in enumerate((("EHR", "Order Placer"), ("LIMS", "Order Filler"), ("RIS, PACS", "Order Filler"))):
    y = R1 + 10 + i * 130 - 10
    a(f'<rect x="{XL-70}" y="{y-20}" width="140" height="40" rx="8" fill="#fff" stroke="{MUTED}" stroke-width="1.5"/>')
    text(XL, y - 3, n, 13, INK, "bold")
    text(XL, y + 12, s, 10, MUTED)
text(XL, R3 + 52, "each keeps its own model", 11, MUTED, italic=True)

# --- the three exchanges
BW, BH = 210, 70
box(XM, R1, BW, BH, "Queue + engine", ["pipes and filters:", "route, translate, enrich"], PIPE)
box(XM, R2, BW, BH, "Topic", ["publish-subscribe:", "whoever subscribed hears it"], TOPIC)
box(XM, R3, BW, BH, "API", ["FHIR RESTful, IHE XDS, MHD:", "data shared where it is held"], API)

# --- receivers and the Composition
box(XR, (R1 + R2) / 2, 180, R2 - R1 + 70, "Receiving systems", ["EHR 1 / 2 / 3, LIMS,", "regional services"], INK)
box(XR, R3 + 40, 180, 84, "Composition", ["shared care record,", "Single Patient Record"], COMP)

L1, L2 = XL + 90 + 4, XM - BW / 2 - 4     # left gap
M1, M2 = XM + BW / 2 + 4, XR - 90 - 4     # right gap

# pipes and filters: messages carry the work, both ways
arrow(L1, R1 - 8, L2, R1 - 8, PIPE, "pipe")
arrow(M1, R1 - 8, M2, R1 - 8, PIPE, "pipe")
arrow(M2, R1 + 10, M1, R1 + 10, PIPE, "pipe")
arrow(L2, R1 + 10, L1, R1 + 10, PIPE, "pipe")
pill(SP1, R1 - 30, "order, report")
pill(SP2, R1 - 30, "message")
# topics: events
arrow(L1, R2, L2, R2, TOPIC, "topic")
arrow(M1, R2, M2, R2, TOPIC, "topic")
pill(SP1, R2 - 22, "event")
pill(SP2, R2 - 22, "event")
# APIs: queries read the data where it is held
arrow(L2, R3, L1, R3, API, "api")
arrow(M2, R3 + 20, M1, R3 + 20, API, "api")
pill(SP1, R3 - 22, "resource")
pill(SP2, R3 + 44, "query")

# the Composition, assembled from the exchanges
# the Composition hears the same messages and events as any other receiver, and queries the APIs
arrow(XM + BW / 2 - 15, R1 + BH / 2 + 3, M2, R3 - 4, PIPE, "pipe", 2.5)
arrow(M1, R2 + 24, M2, R3 + 6, TOPIC, "topic", 2.5)
text(XR, R3 + 100, "assembled from messages,", 11, COMP, "bold")
text(XR, R3 + 115, "events and API queries", 11, COMP, "bold")

# legend
ly = H - 62
for i, (colour, label) in enumerate(((PIPE, "messages carry the work"), (TOPIC, "events say what happened"),
                                     (API, "APIs share the data"))):
    x = 150 + i * 260
    a(f'<line x1="{x}" y1="{ly}" x2="{x+34}" y2="{ly}" stroke="{colour}" stroke-width="3"/>')
    text(x + 42, ly + 4, label, 12, INK, anchor="start")
text(W / 2, H - 22, "The contract is shared; the exchanges differ. openEHR and FHIR profiles define what is exchanged, not where it is stored.",
     12, MUTED, italic=True)


def write(svg_text, name="interop_together"):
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
    else:
        print("rsvg-convert not found: PNG not regenerated")


if __name__ == "__main__":
    a('</svg>')
    write("\n".join(o))
