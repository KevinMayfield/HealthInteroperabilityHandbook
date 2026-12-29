"""Generate images/distribution_primary_mesh.svg for the Introduction (Organisations are distributed systems too):
inside primary care, NHS England's national APIs are the middleware.

The companion of distribution_trust_mesh.py, drawn the same way. A GP practice has no integration engine of its
own. Its GP clinical system connects to NHS England's national services, and they reach the other organisations:
- e-RS referrals to NHS Trusts, and discharge letters back through MESH (Transfer of Care);
- EPS prescriptions to community pharmacy;
- pathology results through MESH (Pathology Messaging, moving to the Pathology FHIR API);
- GP2GP record transfer between practices; GP Connect for other care providers to view the GP record;
- the NHS App and NHS login for patients; PDS for demographics throughout.
What is not national is the pathology order: it goes through local order comms, agreed with the laboratory."""

INK, MUTED, LINK = "#1d2b36", "#55636e", "#8a96a0"
L1, V2 = "#425563", "#2f6db5"

o = []
a = o.append
W, H = 1000, 740
a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif">')
a('<title>Inside primary care: the GP clinical system uses NHS England national APIs as its middleware to reach '
  'other organisations; pathology orders go through local order comms</title>')
a(f'<rect width="{W}" height="{H}" fill="#fff"/>')
a(f'<text x="{W/2}" y="36" text-anchor="middle" font-size="22" font-weight="bold" fill="{INK}">'
  'Inside primary care: NHS England APIs are the middleware</text>')
a(f'<text x="{W/2}" y="60" text-anchor="middle" font-size="13" fill="{MUTED}">'
  'A GP practice has no integration engine: its clinical system uses national services to reach '
  'every other organisation</text>')


def text(x, y, t, size=12, colour=INK, weight="normal", anchor="middle"):
    a(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{colour}">{t}</text>')


HUB = (500, 390)
NAT = "#7c2855"
GP = (500, 125)
SYSTEMS = [  # centre x, centre y, title, sub, what crosses its spoke
    (150, 255, "Pathology laboratory", "LIMS", ("results in: Pathology", "Messaging (MESH), FHIR API")),
    (850, 255, "Community pharmacy", "dispensing", ("EPS prescriptions",)),
    (130, 480, "NHS Trusts", "hospitals", ("e-RS referrals out", "discharge letters in (MESH)")),
    (870, 480, "Other GP practices", "a patient registers", ("GP2GP record transfer",)),
    (320, 650, "Patients", "NHS App, NHS login", ("appointments,", "repeat prescriptions")),
    (680, 650, "Other care providers", "e.g. urgent care", ("GP Connect:", "view the GP record")),
]


def pill(mx, my, msgs, colour, pw=170):
    ph = 8 + 15 * len(msgs)
    a(f'<rect x="{mx-pw/2}" y="{my-ph/2}" width="{pw}" height="{ph}" rx="6" fill="#ffffff" stroke="{colour}" stroke-width="1.5"/>')
    for k, m in enumerate(msgs):
        text(mx, my - ph / 2 + 16 + 15 * k, m, 11, colour, "bold")


# spokes first, so the boxes and labels sit on top
a(f'<line x1="{HUB[0]}" y1="{HUB[1]}" x2="{GP[0]}" y2="{GP[1]}" stroke="{NAT}" stroke-width="4"/>')
for x, y, *_ in SYSTEMS:
    a(f'<line x1="{HUB[0]}" y1="{HUB[1]}" x2="{x}" y2="{y}" stroke="{NAT}" stroke-width="3"/>')
# the pathology order: not national
PATH = SYSTEMS[0]
a(f'<line x1="{GP[0]}" y1="{GP[1]}" x2="{PATH[0]}" y2="{PATH[1]}" stroke="{LINK}" stroke-width="2" stroke-dasharray="6 5"/>')

for x, y, title, sub, msgs in SYSTEMS:
    w, h = 190, 58
    a(f'<rect x="{x-w/2}" y="{y-h/2}" width="{w}" height="{h}" rx="10" fill="#fff" stroke="{L1}" stroke-width="2.5"/>')
    text(x, y - 4, title, 14, L1, "bold")
    text(x, y + 14, sub, 11.5, MUTED)
    pill(HUB[0] + (x - HUB[0]) * 0.52, HUB[1] + (y - HUB[1]) * 0.52, msgs, NAT)

# the GP practice
a(f'<rect x="{GP[0]-130}" y="{GP[1]-34}" width="260" height="68" rx="12" fill="#fff" stroke="{L1}" stroke-width="3"/>')
text(GP[0], GP[1] - 6, "GP practice", 15, L1, "bold")
text(GP[0], GP[1] + 14, "GP clinical system, document management", 11.5, MUTED)
pill(GP[0], (GP[1] + HUB[1]) / 2 + 6, ("PDS, MESH, e-RS, EPS,", "GP Connect, GP2GP"), NAT, 180)

# the pathology order, local
mx, my = (GP[0] + PATH[0]) / 2, (GP[1] + PATH[1]) / 2
a(f'<circle cx="{mx}" cy="{my}" r="12" fill="#fff" stroke="{LINK}" stroke-width="2"/>')
text(mx, my + 5, "?", 15, MUTED, "bold")
text(mx - 16, my - 16, "orders: local order comms", 11.5, MUTED, anchor="end")

# the hub
a(f'<rect x="{HUB[0]-125}" y="{HUB[1]-40}" width="250" height="80" rx="12" fill="#f6eef3" stroke="{NAT}" stroke-width="3"/>')
text(HUB[0], HUB[1] - 8, "NHS England national APIs", 15, NAT, "bold")
text(HUB[0], HUB[1] + 12, "Spine: PDS, MESH, NRL; e-RS, EPS,", 11.5, MUTED)
text(HUB[0], HUB[1] + 28, "GP Connect, GP2GP, NHS login", 11.5, MUTED)

# key
a(f'<line x1="110" y1="712" x2="150" y2="712" stroke="{NAT}" stroke-width="3"/>')
text(160, 716, "national: defined by NHS England’s APIs", 12, MUTED, anchor="start")
a(f'<line x1="520" y1="712" x2="560" y2="712" stroke="{LINK}" stroke-width="2" stroke-dasharray="6 5"/>')
a(f'<circle cx="580" cy="712" r="10" fill="#fff" stroke="{LINK}" stroke-width="2"/>')
text(580, 716, "?", 13, MUTED, "bold")
text(600, 716, "not national: agreed locally", 12, MUTED, anchor="start")


def write(svg_text, name="distribution_primary_mesh"):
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
