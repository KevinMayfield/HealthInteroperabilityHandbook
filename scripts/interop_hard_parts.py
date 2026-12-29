"""Generate images/interop_hard_parts.svg for the handbook introduction (00-Introduction.md): the single golden record
picture that quickly fails, against the three patterns real health architectures are built from.

- The golden record: every EHR sends its data as openEHR or FHIR profiles or Compositions to one central repository,
  the single source of truth. In practice the feeds are often CSV extracts and ETL, and the Single Source of Truth EHR is an analytic
  data platform, not an operational record.
- Pipes and filters with queues: event and document messages (HL7 v2, IHE LTW, ILW, RAD, 360X) through an
  integration engine.
- Topics and publish-subscribe: events, not documents, to whoever has subscribed (FHIR Subscription, MNS).
- APIs: data and documents shared where they are held (IHE XDS and MHD, FHIR RESTful: US Core, EU Health Data API).

A Composition is assembled from these three, not the starting point."""

INK, MUTED = "#1d2b36", "#55636e"
BAD = "#da291c"
PIPE, TOPIC, API = "#0072ce", "#7c2855", "#009639"
COMP = "#00a499"
TINT = {"bad": "#fdf0ef", "pipe": "#eef4fb", "topic": "#f6eef3", "api": "#eef7f0"}

o = []
a = o.append
W, H = 1000, 800
a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif">')
a('<title>Interoperability: the hard parts. One golden record, or pipes and filters, topics and APIs</title>')
a('<defs>')
for name, colour in (("ink", INK), ("bad", BAD), ("pipe", PIPE), ("topic", TOPIC), ("api", API), ("comp", COMP)):
    a(f'<marker id="arr-{name}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
      f'<path d="M0 0 L10 5 L0 10 z" fill="{colour}"/></marker>')
a('</defs>')
a(f'<rect width="{W}" height="{H}" fill="#fff"/>')
a(f'<text x="{W/2}" y="36" text-anchor="middle" font-size="22" font-weight="bold" fill="{INK}">Interoperability: the hard parts</text>')
a(f'<text x="{W/2}" y="60" text-anchor="middle" font-size="13" fill="{MUTED}">The golden record is where the debate often starts; the architecture is built from three patterns, and the Composition comes last</text>')

BW, BH = 170, 54
C1, C2, C3 = 200, 500, 810


def box(cx, cy, title, sub, colour, w=BW, h=BH, dash=None):
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    a(f'<rect x="{cx-w/2}" y="{cy-h/2}" width="{w}" height="{h}" rx="10" fill="#fff" stroke="{colour}" stroke-width="3"{ds}/>')
    a(f'<text x="{cx}" y="{cy-3}" text-anchor="middle" font-size="15" font-weight="bold" fill="{INK}">{title}</text>')
    if sub:
        a(f'<text x="{cx}" y="{cy+15}" text-anchor="middle" font-size="11" fill="{MUTED}">{sub}</text>')


def arrow(x1, y1, x2, y2, colour, marker, label="", ly=None, dash=None):
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    a(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{colour}" stroke-width="3" marker-end="url(#arr-{marker})"{ds}/>')
    if label:
        a(f'<text x="{(x1+x2)/2}" y="{(y1+y2)/2-9 if ly is None else ly}" text-anchor="middle" font-size="11" fill="{INK}">{label}</text>')


def note(cx, cy, *lines, colour=MUTED):
    for i, t in enumerate(lines):
        a(f'<text x="{cx}" y="{cy+i*15}" text-anchor="middle" font-size="11" fill="{colour}">{t}</text>')


def lane(top, key, colour, name, height=150):
    a(f'<rect x="20" y="{top}" width="{W-40}" height="{height}" rx="14" fill="{TINT[key]}"/>')
    a(f'<rect x="20" y="{top}" width="34" height="{height}" rx="14" fill="{colour}"/>')
    a(f'<rect x="40" y="{top}" width="14" height="{height}" fill="{colour}"/>')
    a(f'<text transform="translate(42,{top+height/2}) rotate(-90)" text-anchor="middle" font-size="13" font-weight="bold" fill="#fff">{name}</text>')


def fan(x, cy, colour, marker, label, names=("EHR 1", "EHR 2", "EHR 3")):
    """One sender to three receivers stacked at column 3."""
    for i, n in enumerate(names):
        y = cy + (i - 1) * 36
        a(f'<rect x="{C3-60}" y="{y-14}" width="120" height="28" rx="7" fill="#fff" stroke="{colour}" stroke-width="2"/>')
        a(f'<text x="{C3}" y="{y+5}" text-anchor="middle" font-size="13" fill="{INK}">{n}</text>')
        a(f'<line x1="{x}" y1="{cy}" x2="{C3-64}" y2="{y}" stroke="{colour}" stroke-width="2.5" marker-end="url(#arr-{marker})"/>')
    a(f'<text x="{(x+C3-64)/2}" y="{cy-50}" text-anchor="middle" font-size="11" fill="{INK}">{label}</text>')


# --- 1. The golden record
top = 82
lane(top, "bad", BAD, "Golden record")
cy = top + 75
box(C1, cy, "EHR", "every Trust's record", INK)
box(C2, cy, "openEHR / FHIR", "profiles or Compositions", BAD)
box(C3 + 15, cy, "Single Source of Truth EHR", "in practice, an analytic platform", BAD, w=230, dash="7 5")
arrow(C1 + BW / 2 + 4, cy, C2 - BW / 2 - 4, cy, BAD, "bad")
note((C1 + C2) / 2 - 6, cy - 28, "often CSV", "extracts, ETL", colour=INK)
arrow(C2 + BW / 2 + 4, cy, C3 + 15 - 115 - 4, cy, BAD, "bad")
note((C2 + C3) / 2 - 8, cy - 28, "often bulk", "loads, ETL", colour=INK)
a(f'<text x="{C2}" y="{cy+50}" text-anchor="middle" font-size="12" font-style="italic" fill="{BAD}">quickly fails: no workflow, no events, no routing, a day behind: analytical, not operational</text>')

# --- 2. Pipes and filters, with queues
top = 250
lane(top, "pipe", PIPE, "Pipes + filters")
cy = top + 75
box(C1, cy, "EHR A", "sends what happened", INK)
box(C2, cy, "Queue + engine", "route, translate, enrich", PIPE)
arrow(C1 + BW / 2 + 4, cy, C2 - BW / 2 - 4, cy, PIPE, "pipe")
note((C1 + C2) / 2 - 6, cy - 28, "event and", "document messages", colour=INK)
fan(C2 + BW / 2 + 4, cy, PIPE, "pipe", "")
note(C2, cy + 46, "HL7 v2; IHE LTW, ILW,", "RAD, 360X closed loops")

# --- 3. Topics and publish-subscribe
top = 418
lane(top, "topic", TOPIC, "Topics + pub-sub")
cy = top + 75
box(C1, cy, "EHR B", "announces an event", INK)
box(C2, cy, "Topic", "whoever subscribed hears it", TOPIC)
arrow(C1 + BW / 2 + 4, cy, C2 - BW / 2 - 4, cy, TOPIC, "topic")
note((C1 + C2) / 2 - 6, cy - 28, "events,", "not documents", colour=INK)
fan(C2 + BW / 2 + 4, cy, TOPIC, "topic", "")
note(C2, cy + 46, "FHIR Subscription,", "NHS England MNS")

# --- 4. APIs: data and documents shared where they are held
top = 586
lane(top, "api", API, "APIs")
cy = top + 75
box(C1, cy, "EHR 1 / 2 / 3", "data held at source", INK)
box(C2, cy, "API", "IHE XDS, MHD; FHIR RESTful", API)
box(C3, cy, "Any consumer", "queries when it needs to", INK)
arrow(C2 - BW / 2 - 4, cy, C1 + BW / 2 + 4, cy, API, "api", "read")
arrow(C3 - BW / 2 - 4, cy, C2 + BW / 2 + 4, cy, API, "api", "query")
note(C2, cy + 46, "US Core, EU Health Data API")

a(f'<text x="{W/2}" y="{H-36}" text-anchor="middle" font-size="13" font-weight="bold" fill="{COMP}">Events say what happened, messages carry the work, APIs assemble the record:</text>')
a(f'<text x="{W/2}" y="{H-16}" text-anchor="middle" font-size="13" font-weight="bold" fill="{COMP}">a Composition is built from all three. Starting with it is putting the cart before the horse.</text>')


def write(svg_text, name="interop_hard_parts"):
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
