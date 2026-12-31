"""Generate the Health Infrastructure Patterns diagram for document notifications:

- images/broker_hexagonal.svg: a Topics Broker (Pub/Sub), often an extension of the Trust Integration Engine, drawn as a
  hexagonal architecture. At the core: subscriptions (topics and filters), a Publish-Subscribe Channel and
  notification adapters. One publisher actor (the XDS registry, the EDMS, or the document feed through the TIE)
  publishes with DSUB ITI-54, DSUBm ITI-111 or HL7 v2 MDM_T02; one subscriber and notification recipient actor
  subscribes with DSUB ITI-52 or DSUBm ITI-110, and is notified with DSUB ITI-53, DSUBm ITI-112 or HL7 v2 MDM_T01.

After Alistair Cockburn, Hexagonal Architecture; Hohpe and Woolf, Enterprise Integration Patterns; IHE ITI DSUB and
DSUBm. Reuses the drawing helpers in data_mesh_planes.py. Run: python3 scripts/broker_hexagonal.py
"""
import math

from data_mesh_planes import Svg, write, INK, MUTED, OPS, GOV, PLAT, PIPE, EVT, DOC


def hexagonal():
    s = Svg(1000, 764, "A Topics Broker (Pub/Sub) for document notifications, drawn as a hexagonal architecture: publishers publish with DSUB, DSUBm or MDM_T02; subscribers subscribe with DSUB or DSUBm and are notified with DSUB, DSUBm or MDM_T01")
    s.text(500, 34, "Document notifications: a Topics Broker (Pub/Sub)", 22, INK, bold=True)
    s.text(500, 57, "Often an extension of the Trust Integration Engine. A notification says a document exists; the recipient then fetches it.", 12, MUTED)

    cx, cy, r = 500, 375, 245
    pts = [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in (30, 90, 150, 210, 270, 330)]
    s.a('<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts) +
        f'" fill="{GOV}" fill-opacity="0.06" stroke="{GOV}" stroke-width="3"/>')
    s.text(cx, 196, "Topics Broker (Pub/Sub)", 15, GOV, bold=True)
    s.text(cx, 212, "an extension of the TIE, or its own service", 11, MUTED)

    s.box(400, 236, 200, 60, "Subscriptions", ["topics and filters:", "who wants which documents"], PLAT)
    s.box(400, 330, 200, 60, "Publish-Subscribe Channel", ["one event, every subscriber"], PLAT)
    s.box(400, 424, 200, 60, "Notification adapters", ["DSUB, FHIR Subscription", "or HL7 v2 MDM_T01"], PLAT)
    s.arrow(500, 296, 500, 330, PLAT, 2.5)
    s.arrow(500, 390, 500, 424, PLAT, 2.5)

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
        s.text(x + w / 2, y + 38, "IHE actor", 9, col, bold=True)
        for i, t in enumerate(sub):
            s.text(x + w / 2, y + 58 + i * 13, t, 10, MUTED)
        for i, t in enumerate(note):
            s.text(x + w / 2, y + h - 14 - (len(note) - 1 - i) * 13, t, 10, col, bold=True)

    # publisher: one actor, three formats
    actor(30, 250, 150, 300, "Publisher", ["Document Metadata", "Publisher: the XDS", "registry, the EDMS, or", "the document feed", "through the TIE"],
          ["one event:", "a document", "was published"], DOC)
    for msg, how, yc in (("DSUB ITI-54", "SOAP", 320), ("DSUBm ITI-111", "FHIR", 410), ("HL7 v2 MDM_T02", "the feed itself", 500)):
        px = edge_x(yc, -1)
        port(px, yc, DOC)
        s.arrow(180, yc, px - 8, yc, DOC, 2.5)
        w = 10 + 6.2 * len(msg)
        c = max((180 + px - 8) / 2, 180 + w / 2 + 6)
        s.chip(c, yc - 14, msg, DOC)
        s.text(c, yc + 16, how, 10, DOC, bold=True)
        wire(px + 8, yc, 400, 360)

    # subscriber and notification recipient: one actor, subscribe in, notify out
    actor(850, 215, 120, 350, "Subscriber", ["and Notification", "Recipient:", "EPR, GP system,", "shared care", "record, apps"],
          ["then fetches:", "ITI-18/43 or", "ITI-67/68"], OPS)
    rows = [("DSUB ITI-52", 250, "subscribe", EVT, True, (600, 266)),
            ("DSUBm ITI-110", 305, "subscribe (FHIR)", EVT, True, (600, 266)),
            ("DSUB ITI-53", 405, "notify", OPS, False, (600, 454)),
            ("DSUBm ITI-112", 460, "notify (FHIR)", OPS, False, (600, 454)),
            ("HL7 v2 MDM_T01", 515, "notify (message)", OPS, False, (600, 454))]
    for msg, yc, label, col, inbound, (tx, ty) in rows:
        px = edge_x(yc, 1)
        port(px, yc, col)
        if inbound:
            s.arrow(850, yc, px + 8, yc, col, 2.5)
        else:
            s.arrow(px + 8, yc, 850, yc, col, 2.5)
        s.chip((px + 8 + 850) / 2, yc - 14, msg, col)
        s.text((px + 8 + 850) / 2, yc + 16, label, 10, col, bold=True)
        wire(tx, ty, px - 8, yc)

    s.text(105, 235, "Publish", 13, INK, bold=True)
    s.text(910, 200, "Subscribe and notify", 13, INK, bold=True)

    s.a(f'<rect x="60" y="636" width="880" height="44" rx="8" fill="{OPS}" fill-opacity="0.08" stroke="{OPS}" stroke-width="1.5"/>')
    s.text(500, 654, "A notification is an anemic event: it says a document exists, not what it says", 12, INK, bold=True)
    s.text(500, 671, "Topics: DSUB (SOAP) or DSUBm (FHIR Subscriptions). Messages: HL7 v2 MDM_T01, the notification without the document", 11, MUTED)

    lx = 250
    for t, col in (("publish", DOC), ("subscribe", EVT), ("notify", OPS), ("core pattern", PLAT)):
        s.a(f'<rect x="{lx}" y="702" width="14" height="14" rx="3" fill="{col}"/>')
        s.text(lx + 20, 714, t, 11, INK, "start")
        lx += 20 + 6.3 * len(t) + 60
    s.text(500, 748, "After Alistair Cockburn, Hexagonal Architecture; Hohpe and Woolf, Publish-Subscribe Channel; IHE ITI DSUB and DSUBm", 10, MUTED)
    return s.svg()


if __name__ == "__main__":
    write(hexagonal(), "broker_hexagonal")
