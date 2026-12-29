"""Generate the handbook diagram images/event_signals.svg: events are emitted where a message or a specimen passes a signal."""

INK, MUTED = "#1d2b36", "#55636e"
MSG, SPEC, ANN = "#0072ce", "#7c2855", "#ed8b00"
MONO = 'font-family="Menlo, Consolas, monospace"'

o = []
a = o.append
W, H = 960, 660
a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif">')
a('<title>Where events are emitted: when a message or a specimen passes a signal</title>')
a(f'<rect width="{W}" height="{H}" fill="#fff"/>')
a(f'<text x="480" y="36" text-anchor="middle" font-size="22" font-weight="bold" fill="{INK}">Where events are emitted</text>')
a(f'<text x="480" y="60" text-anchor="middle" font-size="13" fill="{MUTED}">An event is emitted when a message or a specimen passes a signal: the point where something changes state</text>')


def track(y, colour, x1=40, x2=930):
    a(f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="{colour}" stroke-width="8" stroke-linecap="round"/>')


def station(x, y, name, sub, colour):
    a(f'<circle cx="{x}" cy="{y}" r="11" fill="#fff" stroke="{colour}" stroke-width="4"/>')
    a(f'<text x="{x}" y="{y + 30}" text-anchor="middle" font-size="12" font-weight="bold" fill="{INK}">{name}</text>')
    if sub:
        a(f'<text x="{x}" y="{y + 44}" text-anchor="middle" font-size="10" fill="{MUTED}">{sub}</text>')


def signal(x, y):
    """Colour-light signal standing beside the line at (x, y): green aspect."""
    a(f'<line x1="{x}" y1="{y - 6}" x2="{x}" y2="{y - 34}" stroke="{INK}" stroke-width="3"/>')
    a(f'<rect x="{x - 8}" y="{y - 62}" width="16" height="30" rx="4" fill="{INK}"/>')
    a(f'<circle cx="{x}" cy="{y - 54}" r="4" fill="#5a2a2a"/>')
    a(f'<circle cx="{x}" cy="{y - 41}" r="4.5" fill="#3ddc84"/>')


def chip(x, y, code):
    w = 9 + 7.4 * len(code)
    a(f'<rect x="{x - w / 2}" y="{y}" width="{w}" height="18" rx="4" fill="{INK}"/>')
    a(f'<text x="{x}" y="{y + 13}" text-anchor="middle" font-size="11" font-weight="bold" fill="#fff" {MONO}>{code}</text>')


def label(x, y, lines):
    for i, t in enumerate(lines):
        a(f'<text x="{x}" y="{y + i * 13}" text-anchor="middle" font-size="11" fill="{INK}">{t}</text>')


# --- message line ------------------------------------------------------------
T1 = 216
track(T1, MSG)
for x, n, s in [(70, "Hospital", "Order Placer"), (360, "Hub", "routes"), (560, "Laboratory", "Order Filler (LIMS)"),
                (905, "Depot", "shared care record")]:
    station(x, T1, n, s, MSG)
msg_signals = [
    (150, "A28/A31", ["patient registered", "or updated"]),
    (250, "O21", ["order placed", "or cancelled"]),
    (470, "O51", ["order accepted, rejected", "or status changed"]),
    (745, "R01", ["report preliminary,", "final or corrected"]),
    (835, "T01/T02", ["document", "published"]),
]
for x, code, lines in msg_signals:
    signal(x, T1)
    chip(x, T1 - 88, code)
    label(x, T1 - 112, lines)
    a(f'<line x1="{x}" y1="{T1 + 6}" x2="{x}" y2="306" stroke="{ANN}" stroke-width="2" stroke-dasharray="5 4"/>')
    a(f'<path d="M{x - 5} 299 L{x} 307 L{x + 5} 299" fill="none" stroke="{ANN}" stroke-width="2"/>')

# --- announcements band --------------------------------------------------------
a(f'<rect x="40" y="308" width="890" height="50" rx="8" fill="#fff4e5" stroke="{ANN}" stroke-width="2"/>')
a(f'<text x="485" y="329" text-anchor="middle" font-size="13" font-weight="bold" fill="{INK}">Announcement: an event notification</text>')
a(f'<text x="485" y="347" text-anchor="middle" font-size="11" fill="{MUTED}">to whoever needs to know: the requesting hospital, the hub, the laboratory, national services (MNS)</text>')

# --- specimen line -------------------------------------------------------------
T2 = 456
track(T2, SPEC)
for x, n, s in [(70, "Ward", "collection"), (245, "Dispatch", "hospital lab"), (430, "Hub", "courier"),
                (610, "Reception", "laboratory"), (790, "Processing", "laboratory")]:
    station(x, T2, n, None, SPEC)
spec_signals = [
    (155, "S38/S39", ["containers prepared,", "specimen collected"]),
    (335, "S41", ["specimen", "departed"]),
    (520, "S42", ["specimen", "arrived"]),
    (700, "S43/S44", ["specimen accepted", "or rejected"]),
    (880, "S50", ["derived specimen,", "e.g. DNA extract"]),
]
for x, code, lines in spec_signals:
    signal(x, T2)
    chip(x, T2 + 48, code)
    label(x, T2 + 80, lines)
    a(f'<line x1="{x}" y1="{T2 - 64}" x2="{x}" y2="360" stroke="{ANN}" stroke-width="2" stroke-dasharray="5 4"/>')
    a(f'<path d="M{x - 5} 367 L{x} 359 L{x + 5} 367" fill="none" stroke="{ANN}" stroke-width="2"/>')

# line headings, drawn last on a white background so lines pass behind them
for (x, y, w, colour, text) in [(34, 70, 238, MSG, "Message line: orders and reports"),
                                (34, 378, 250, SPEC, "Specimen line: the physical journey")]:
    a(f'<rect x="{x}" y="{y}" width="{w}" height="20" fill="#fff"/>')
    a(f'<text x="{x + 6}" y="{y + 15}" font-size="13" font-weight="bold" fill="{colour}">{text}</text>')

# footer
a(f'<rect x="40" y="586" width="890" height="56" rx="8" fill="#f4f6f8" stroke="#d8dde1" stroke-width="2"/>')
a(f'<text x="485" y="609" text-anchor="middle" font-size="13" font-weight="bold" fill="{INK}">A signal is where something changes state: a message is sent or accepted, or a specimen is scanned at a handover</text>')
a(f'<text x="485" y="628" text-anchor="middle" font-size="11" fill="{MUTED}">Codes are HL7 Table 0003 event types. The specimen line is tracked with IHE Specimen Event Tracking and GS1 scans (chapter 10).</text>')

a('</svg>')

def write(svg_text, name="event_signals"):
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
    write("\n".join(o))
