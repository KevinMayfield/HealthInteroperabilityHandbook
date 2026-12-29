"""Through the tunnel: the NHS COVID Pass.

Test results arrive as HL7 v2 trains over NPEx, vaccinations as CSV trains over MESH
into existing analytic databases. Two national FHIR APIs (COVID-19 test results and vaccinations) combine into one
signed 2D barcode, readable across Europe through the EU Digital COVID Certificate.
Writes images/covid_pass_tunnel.svg and, if rsvg-convert is installed, a PNG.
"""
import os
import random
import shutil
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "images", "covid_pass_tunnel")

INK, GREY, LIGHT = "#1d2b36", "#55636e", "#8a8f94"
BLUE, PLUM, PANEL, TUNNEL = "#0072ce", "#7c2855", "#f5f7f9", "#dcebf7"


def text(x, y, s, size=12, anchor="middle", weight="normal", fill=INK, style=""):
    w = ' font-weight="bold"' if weight == "bold" else ""
    st = f' font-style="{style}"' if style else ""
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}"{w}{st} fill="{fill}">{s}</text>'


def yard(x, y, label, sub, w=170):
    h = 100
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#fff" stroke="{GREY}" stroke-width="2"/>']
    for i in range(3):
        ly = y + 18 + i * 13
        out.append(f'<line x1="{x + 18}" y1="{ly}" x2="{x + w - 18}" y2="{ly}" stroke="{LIGHT}" stroke-width="3"/>')
    for dx, row in ((32, 0), (82, 1), (56, 2)):
        out.append(f'<rect x="{x + dx}" y="{y + 12 + row * 13}" width="34" height="11" fill="#c9a3b6"/>')
    out.append(text(x + w / 2, y + 74, label, 13, weight="bold"))
    out.append(text(x + w / 2, y + 90, sub, 11, fill=GREY))
    return out


def qr(x, y, size=84, n=21):
    """An illustrative QR code: finder patterns plus random modules (not a real code)."""
    m = size / n
    rnd = random.Random(2021)
    out = [f'<rect x="{x - 6}" y="{y - 6}" width="{size + 12}" height="{size + 12}" rx="6" fill="#fff" stroke="{INK}" stroke-width="2"/>']

    def finder(r, c):
        return r < 7 and c < 7 or r < 7 and c >= n - 7 or r >= n - 7 and c < 7

    for r in range(n):
        for c in range(n):
            if finder(r, c):
                continue
            if rnd.random() < 0.45:
                out.append(f'<rect x="{x + c * m:.1f}" y="{y + r * m:.1f}" width="{m:.1f}" height="{m:.1f}" fill="{INK}"/>')
    for r, c in ((0, 0), (0, n - 7), (n - 7, 0)):
        fx, fy = x + c * m, y + r * m
        out.append(f'<rect x="{fx + m / 2:.1f}" y="{fy + m / 2:.1f}" width="{6 * m:.1f}" height="{6 * m:.1f}" fill="none" stroke="{INK}" stroke-width="{m:.1f}"/>')
        out.append(f'<rect x="{fx + 2 * m:.1f}" y="{fy + 2 * m:.1f}" width="{3 * m:.1f}" height="{3 * m:.1f}" fill="{INK}"/>')
    return out


def train(x, y, loco, steam=False):
    """A small locomotive pulling two wagons along a line at height y."""
    out = [f'<rect x="{x}" y="{y - 9}" width="30" height="18" rx="3" fill="{loco}"/>']
    if steam:
        out.append(f'<rect x="{x + 4}" y="{y - 16}" width="6" height="8" fill="{loco}"/>')
    for i in range(2):
        out.append(f'<rect x="{x + 34 + i * 26}" y="{y - 8}" width="22" height="16" rx="2" fill="#c9a3b6" stroke="{INK}" stroke-width="1"/>')
    return out


def main():
    W, H = 960, 570
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif">',
         "<title>Through the tunnel: the NHS COVID Pass</title>",
         f'<rect width="{W}" height="{H}" fill="#fff"/>',
         text(480, 36, "Through the tunnel: the NHS COVID Pass", 22, weight="bold"),
         text(480, 60, "HL7 v2/v3 and CSV trains fill the yards; two FHIR APIs combine into one signed 2D barcode, read across Europe",
              13, fill=GREY)]

    # Panels and tunnel
    s += [f'<rect x="30" y="80" width="510" height="340" rx="12" fill="{PANEL}"/>',
          text(42, 106, "England", 13, "start", "bold", GREY),
          f'<rect x="630" y="80" width="300" height="340" rx="12" fill="{PANEL}"/>',
          text(910, 106, "Europe", 13, "end", "bold", GREY),
          f'<rect x="550" y="80" width="70" height="340" fill="{TUNNEL}"/>',
          text(585, 440, "Channel Tunnel", 12, fill=BLUE)]

    # Inbound trains: HL7 v2 results over NPEx, CSV vaccinations over MESH
    for y, colour, label, src1, src2, steam in (
            (170, GREY, "HL7 v2/v3 over NPEx", "NHS and", "commercial labs", False),
            (330, INK, "CSV over MESH", "GP practices,", "vaccination sites", True)):
        s += [f'<line x1="56" y1="{y}" x2="200" y2="{y}" stroke="{colour}" stroke-width="6"/>',
              f'<circle cx="56" cy="{y}" r="9" fill="#fff" stroke="{INK}" stroke-width="3"/>',
              text(42, y + 28, src1, 11, "start", fill=GREY),
              text(42, y + 42, src2, 11, "start", fill=GREY),
              text(128, y - 22, label, 11, weight="bold", fill=colour)]
        s += train(78, y, colour, steam)

    # FHIR lines from the two yards to the COVID Pass junction
    jx, jy = 420, 250
    s += [f'<path d="M350 170 C390 170, 385 {jy}, {jx} {jy}" fill="none" stroke="{BLUE}" stroke-width="8"/>',
          f'<path d="M350 330 C390 330, 385 {jy}, {jx} {jy}" fill="none" stroke="{BLUE}" stroke-width="8"/>',
          text(384, 156, "FHIR API", 11, weight="bold", fill=BLUE),
          text(384, 356, "FHIR API", 11, weight="bold", fill=BLUE)]
    s += yard(200, 120, "National yard", "COVID-19 test results", 150)
    s += yard(200, 280, "Analytic databases", "existing; vaccinations", 150)

    # Export line through the tunnel
    s += [f'<path d="M{jx} {jy} H850" fill="none" stroke="{PLUM}" stroke-width="10" stroke-linecap="round"/>',
          f'<path d="M550 {jy} H620" stroke="#ffffff" stroke-width="4" stroke-dasharray="8 8"/>',
          f'<polygon points="680,{jy - 10} 700,{jy} 680,{jy + 10}" fill="#ffffff"/>',
          f'<polygon points="780,{jy - 10} 800,{jy} 780,{jy + 10}" fill="#ffffff"/>']

    # Junction: NHS COVID Pass, where UK Core codes are mapped to EU codes
    s += [f'<circle cx="{jx}" cy="{jy}" r="16" fill="#fff" stroke="{INK}" stroke-width="4"/>',
          text(jx - 4, jy + 44, "NHS COVID Pass", 13, "start", "bold"),
          text(jx - 4, jy + 60, "NHS App, or on paper", 11, "start", fill=GREY),
          text(jx - 4, jy + 80, "UK Core codes mapped", 11, "start", "bold", PLUM),
          text(jx - 4, jy + 94, "to EU codes here", 11, "start", "bold", PLUM)]

    # The QR code: the wagon that crosses the border
    s += [f'<line x1="480" y1="212" x2="480" y2="{jy - 6}" stroke="{PLUM}" stroke-width="2" stroke-dasharray="4 4"/>']
    s += qr(450, 148, 60)
    s += [text(480, 134, "Signed 2D barcode", 11, weight="bold", fill=PLUM)]

    # Europe: verifier
    s += [f'<circle cx="850" cy="{jy}" r="14" fill="#fff" stroke="{INK}" stroke-width="4"/>',
          text(850, jy + 38, "Verifier app", 13, weight="bold"),
          text(850, jy + 54, "EU border or venue,", 11, fill=GREY),
          text(850, jy + 68, "checks the signature with", 11, fill=GREY),
          text(850, jy + 82, "keys shared through", 11, fill=GREY),
          text(850, jy + 96, "the EU gateway", 11, fill=GREY),
          text(740, jy - 30, "EU Digital COVID", 12, weight="bold", fill=PLUM),
          text(740, jy - 16, "Certificate format", 12, weight="bold", fill=PLUM)]

    # Gauge box
    s += [f'<rect x="30" y="456" width="900" height="64" rx="8" fill="#f3e9ee" stroke="{PLUM}" stroke-width="2"/>',
          f'<text x="480" y="482" text-anchor="middle" font-size="13" fill="{INK}"><tspan font-weight="bold" fill="{PLUM}">Same gauge both sides:</tspan>'
          " one agreed data set (vaccine type, product, dose, test result), signed and carried in a QR code</text>",
          text(480, 504, "UK Core vaccine codes are mapped to EU codes when the barcode is made, so the difference never crosses the border", 13),
          text(480, 550, "Recognised by the EU as equivalent to its own certificate from October 2021: conform once, accepted across the network.",
               12, style="italic", fill=PLUM),
          "</svg>"]

    with open(OUT + ".svg", "w") as f:
        f.write("".join(s))
    if shutil.which("rsvg-convert"):
        subprocess.run(["rsvg-convert", "-w", "1600", OUT + ".svg", "-o", OUT + ".png"], check=True)


if __name__ == "__main__":
    main()
