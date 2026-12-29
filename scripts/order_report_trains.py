"""Generate the chapter 3 train diagrams, in the style of chapter 1:

- images/order_report_trains.svg: an order message train goes out, a report message train comes back
- images/spell_trains.svg: several orders go out with the same Hospital Provider Spell Number, several reports come back
- images/unsolicited_trains.svg: a report from another provider arrives without an order to match
- images/placer_group_trains.svg: several tests ordered together share a Placer Group Number
- images/reflex_trains.svg: a reflex order from pathology to genomics, linked by the Filler Order Number
- images/subcontract_trains.svg: a sub-contracted order (IHE ILW LAB-35 / LAB-36), placed under the laboratory's Filler Order Number
"""

INK, MUTED = "#1d2b36", "#55636e"
WAGON_FILL, WAGON_EDGE, SLEEPER = "#f3e9ee", "#7c2855", "#c9a3b6"
V2, MATCH, MISSING = "#ed8b00", "#0072ce", "#c8102e"

o = []


def a(s):
    o.append(s)


def begin(w, h, title, heading, sub):
    o.clear()
    a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" font-family="Helvetica, Arial, sans-serif">')
    a(f'<title>{title}</title>')
    a(f'<rect width="{w}" height="{h}" fill="#fff"/>')
    a(f'<text x="{w / 2}" y="36" text-anchor="middle" font-size="22" font-weight="bold" fill="{INK}">{heading}</text>')
    a(f'<text x="{w / 2}" y="60" text-anchor="middle" font-size="13" fill="{MUTED}">{sub}</text>')


def track(x1, x2, y):
    a(f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="{WAGON_EDGE}" stroke-width="4"/>')
    a(f'<line x1="{x1}" y1="{y + 12}" x2="{x2}" y2="{y + 12}" stroke="{WAGON_EDGE}" stroke-width="4"/>')
    for x in range(x1 + 10, x2, 30):
        a(f'<line x1="{x}" y1="{y - 4}" x2="{x}" y2="{y + 16}" stroke="{SLEEPER}" stroke-width="3"/>')


def wheels(x, w, ybase):
    for cx in (x + 16, x + w - 16):
        a(f'<circle cx="{cx}" cy="{ybase - 12}" r="9" fill="{INK}"/>')


def coupling(x, ybase):
    a(f'<line x1="{x}" y1="{ybase - 32}" x2="{x + 8}" y2="{ybase - 32}" stroke="{INK}" stroke-width="3"/>')


def wagon(x, ybase, title, lines, w=124, highlight=None, missing=None):
    """Labelled wagon. ybase = rail y. `highlight` marks a matching identifier in blue,
    `missing` an identifier that should be there but isn't, in red. Returns (right edge, spots)."""
    h = 72 + 16 * max(0, len(lines) - 2)
    y = ybase - 20 - h
    a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="{WAGON_FILL}" stroke="{WAGON_EDGE}" stroke-width="2.5"/>')
    a(f'<text x="{x + w / 2}" y="{y + 22}" text-anchor="middle" font-size="13" font-weight="bold" fill="{INK}">{title}</text>')
    spots = {}
    for i, t in enumerate(lines):
        ty = y + 42 + i * 16
        if t == highlight or (isinstance(highlight, (list, tuple)) and t in highlight):
            a(f'<rect x="{x + 6}" y="{ty - 12}" width="{w - 12}" height="16" rx="3" fill="#dcebf9" stroke="{MATCH}" stroke-width="1.5"/>')
            a(f'<text x="{x + w / 2}" y="{ty}" text-anchor="middle" font-size="10.5" font-weight="bold" fill="{MATCH}">{t}</text>')
            spots[t] = (x + w / 2, ty - 4)
        elif t == missing:
            a(f'<rect x="{x + 6}" y="{ty - 12}" width="{w - 12}" height="16" rx="3" fill="#fff" stroke="{MISSING}" stroke-width="1.5" stroke-dasharray="4 3"/>')
            a(f'<text x="{x + w / 2}" y="{ty}" text-anchor="middle" font-size="10.5" font-weight="bold" fill="{MISSING}">{t}</text>')
        else:
            a(f'<text x="{x + w / 2}" y="{ty}" text-anchor="middle" font-size="10.5" fill="{MUTED}">{t}</text>')
    wheels(x, w, ybase)
    return x + w, spots


def loco(x, ybase, label, sub, facing, w=124):
    y = ybase - 88
    a(f'<rect x="{x}" y="{y}" width="{w}" height="68" rx="7" fill="{V2}"/>')
    wx = x + w - 28 if facing == "right" else x + 10
    a(f'<rect x="{wx}" y="{y + 9}" width="18" height="15" rx="2" fill="#ffffff" opacity="0.8"/>')
    a(f'<text x="{x + w / 2}" y="{y + 42}" text-anchor="middle" font-size="15" font-weight="bold" fill="#fff">{label}</text>')
    a(f'<text x="{x + w / 2}" y="{y + 58}" text-anchor="middle" font-size="10" fill="#fff">{sub}</text>')
    for dx, dy, r in ((22, -8, 5), (15, -20, 7), (7, -34, 9)):
        sx = x + dx if facing == "right" else x + w - dx
        a(f'<circle cx="{sx}" cy="{y + dy}" r="{r}" fill="#b8bec4"/>')
    wheels(x, w, ybase)
    return x + w


def train(x, ybase, parts):
    spots = {}
    for i, p in enumerate(parts):
        if p[0] == "loco":
            x = loco(x, ybase, *p[1:])
        else:
            x, s = wagon(x, ybase, *p[1:])
            spots.update({(p[1], k): v for k, v in s.items()})
        if i < len(parts) - 1:
            coupling(x, ybase)
            x += 8
    return x, spots


def train_width(n):
    """Width of a train of n vehicles, 124 wide with 8 px couplings."""
    return n * 124 + (n - 1) * 8


def pill(x, y, text, spacing=1.5):
    w = 14 + (7.7 + spacing) * len(text)
    a(f'<rect x="{x}" y="{y}" width="{w}" height="24" rx="12" fill="{INK}"/>')
    a(f'<text x="{x + w / 2}" y="{y + 16.5}" text-anchor="middle" font-size="11" font-weight="bold" letter-spacing="{spacing}" fill="#fff">{text}</text>')


def station(x, title, sub, sub2, y=128, h=350, w=128):
    a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="#eef1f4" stroke="{INK}" stroke-width="3"/>')
    a(f'<path d="M{x - 8} {y + 2} L{x + w / 2} {y - 32} L{x + w + 8} {y + 2} z" fill="{INK}"/>')
    a(f'<text x="{x + w / 2}" y="{y + 30}" text-anchor="middle" font-size="14" font-weight="bold" fill="{INK}">{title}</text>')
    a(f'<text x="{x + w / 2}" y="{y + 48}" text-anchor="middle" font-size="11" fill="{MUTED}">{sub}</text>')
    a(f'<text x="{x + w / 2}" y="{y + 63}" text-anchor="middle" font-size="11" fill="{MUTED}">{sub2}</text>')


def note(x, y, w, lines, colour, bold_first=True, fill="#fff"):
    h = 12 + 15 * len(lines)
    a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{colour}" stroke-width="2"/>')
    for i, t in enumerate(lines):
        weight = "bold" if (i == 0 and bold_first) else "normal"
        fc = colour if (i == 0 and bold_first) else INK
        a(f'<text x="{x + w / 2}" y="{y + 20 + i * 15}" text-anchor="middle" font-size="11" font-weight="{weight}" fill="{fc}">{t}</text>')


def arrow(x, y, length, label, label_x):
    """Direction arrow: positive length points right."""
    a(f'<text x="{label_x}" y="{y + 4}" text-anchor="middle" font-size="12" fill="{MUTED}">{label}</text>')
    a(f'<path d="M{x} {y} l{length} 0" stroke="{INK}" stroke-width="2.5"/>')
    tip = x + length
    d = 8 if length > 0 else -8
    a(f'<path d="M{tip - d / 2} {y - 6} l{d} 6 l{-d} 6" fill="{INK}"/>')


def footer(y, w, heading, lines):
    h = 36 + 17 * len(lines)
    a(f'<rect x="40" y="{y}" width="{w - 80}" height="{h}" rx="8" fill="#f3e9ee" stroke="{WAGON_EDGE}" stroke-width="2"/>')
    a(f'<text x="{w / 2}" y="{y + 26}" text-anchor="middle" font-size="14" font-weight="bold" fill="{WAGON_EDGE}">{heading}</text>')
    for i, t in enumerate(lines):
        a(f'<text x="{w / 2}" y="{y + 46 + i * 17}" text-anchor="middle" font-size="12" fill="{INK}">{t}</text>')


# =============================================================================
# 1. The order goes out, the report comes back
# =============================================================================
def order_report():
    begin(960, 640,
          'The order goes out, the report comes back: an order message train carries the Patient and Service Request wagons; '
          'the report message train brings back Diagnostic Report, Observation, Service Request and Patient wagons, quoting the same Order Placer Number',
          "The order goes out, the report comes back",
          "The report train carries the same identifiers as the order train, so the hospital can match one to the other")
    station(24, "Hospital", "Order Placer", "EPR")
    station(808, "Laboratory", "Order Filler", "LIMS")

    Y1 = 268
    track(152, 808, Y1)
    pill(170, 128, "ORDER MESSAGE TRAIN")
    _, s1 = train(156, Y1, [("wagon", "Patient", ["NHS Number", "MRN"]),
                            ("wagon", "Service Request", ["Test code", "Order Placer Number"], 124, "Order Placer Number"),
                            ("loco", "Order", "OML_O21 or FHIR", "right")])
    arrow(750, Y1 + 40, 30, "Out: the hospital asks for a test", 660)

    Y2 = 448
    track(152, 808, Y2)
    train(156, Y2, [("loco", "Report", "ORU_R01 or FHIR", "left"),
                    ("wagon", "Diagnostic Report", ["Order Placer Number", "Status: final"], 124, "Order Placer Number"),
                    ("wagon", "Observation", ["Results", "LOINC, SNOMED CT"]),
                    ("wagon", "Service Request", ["Test code", "Order Placer Number"]),
                    ("wagon", "Patient", ["NHS Number", "MRN"])])
    pill(170, Y2 + 30, "REPORT MESSAGE TRAIN")
    arrow(548, Y2 + 42, -30, "Back: the laboratory reports", 640)

    # the match: the two wagons sit one above the other
    x1, _ = s1[("Service Request", "Order Placer Number")]
    yt, yb = Y1 - 20, Y2 - 92
    a(f'<line x1="{x1}" y1="{yt}" x2="{x1}" y2="{yb - 4}" stroke="{MATCH}" stroke-width="2.5" stroke-dasharray="6 5"/>')
    a(f'<path d="M{x1 - 6} {yb - 12} L{x1} {yb - 2} L{x1 + 6} {yb - 12}" fill="none" stroke="{MATCH}" stroke-width="2.5"/>')
    my = (Y1 + 16 + yb) / 2 + 4
    a(f'<rect x="{x1 + 14}" y="{my - 14}" width="184" height="22" rx="11" fill="#fff" stroke="{MATCH}" stroke-width="1.5"/>')
    a(f'<text x="{x1 + 106}" y="{my + 1}" text-anchor="middle" font-size="11" font-weight="bold" fill="{MATCH}">same Order Placer Number</text>')

    footer(540, 960, "The closed loop: the report quotes the order",
           ["Same Patient wagon (NHS Number and MRN), same Order Placer Number: the report is filed against the right patient and the order is closed.",
            "Without the Order Placer Number the report is unsolicited, and has to be matched by hand."])
    a('</svg>')
    return "\n".join(o)


# =============================================================================
# 2. One spell, many orders and reports
# =============================================================================
def spell():
    W = 960
    lanes = [("Radiology", "RIS", "CT chest", "CT report"),
             ("Pathology", "LIMS", "Biopsy", "Histopathology"),
             ("Genomics", "GLH LIMS", "Tumour panel", "Genomic report")]
    LANE0, LANE_H = 112, 262
    H = LANE0 + LANE_H * len(lanes) + 112
    begin(W, H,
          'One spell, many orders: three orders leave the hospital with the same Hospital Provider Spell Number, and three reports come back quoting it, '
          'so the hospital can bring them together for the MDT',
          "One spell, many orders",
          "Every order and every report in the same period of care carries the same Hospital Provider Spell Number")

    station(24, "Hospital", "Order Placer", "EPR", y=LANE0 + 8, h=LANE_H * len(lanes) - 24)
    note(30, LANE0 + 90, 116, ["Spell SP123456", "CT report", "Histopathology", "Genomic report", "together, for", "the MDT"], MATCH)

    for i, (service, system, test, report) in enumerate(lanes):
        top = LANE0 + i * LANE_H
        station(808, service, "Order Filler", system, y=top + 8, h=LANE_H - 34)
        y_out, y_back = top + 104, top + 240
        track(152, 808, y_out)
        track(152, 808, y_back)
        train(808 - 12 - train_width(4), y_out,
              [("wagon", "Patient", ["NHS Number", "MRN"]),
               ("wagon", "Encounter", ["Spell SP123456", "issued by REM"], 124, "Spell SP123456"),
               ("wagon", "Service Request", [test, "Order Placer Number"]),
               ("loco", "Order", "OML_O21 or FHIR", "right")])
        train(156, y_back,
              [("loco", "Report", "ORU_R01 or FHIR", "left"),
               ("wagon", "Diagnostic Report", [report, "Order Placer Number"]),
               ("wagon", "Encounter", ["Spell SP123456", "issued by REM"], 124, "Spell SP123456"),
               ("wagon", "Patient", ["NHS Number", "MRN"])])
        if i == 0:
            pill(170, top + 2, "ORDERS OUT")
            pill(692, y_back - 64, "REPORTS BACK", 0.6)

    footer(LANE0 + LANE_H * len(lanes) + 4, W, "One spell number, many loops",
           ["Each order closes its own loop with its Order Placer Number. The spell number ties the loops together:",
            "every report for this period of care can be found and shown side by side. Without it, each report links only to the patient."])
    a('</svg>')
    return "\n".join(o)


# =============================================================================
# 3. Unsolicited results
# =============================================================================
def unsolicited():
    W, H = 960, 680
    begin(W, H,
          'Unsolicited results: a report for the hospital\'s own order quotes its Order Placer Number and closes the order; '
          'a report from another provider, after an emergency admission elsewhere, arrives without one and can only be matched to the patient',
          "Unsolicited results: a train nobody booked",
          "Reports from tests done by other providers arrive without one of our order numbers")

    station(24, "Hospital", "EPR", "", y=128, h=400, w=150)
    station(808, "Our laboratory", "Order Filler", "LIMS", y=128, h=170)
    station(808, "Another hospital", "emergency admission", "its own LIMS", y=344, h=184)

    # expected: our own report
    Y1 = 268
    track(176, 808, Y1)
    pill(190, 112, "BOOKED: OUR OWN ORDER")
    train(180, Y1, [("loco", "Report", "ORU_R01 or FHIR", "left"),
                    ("wagon", "Diagnostic Report", ["Order Placer Number", "Status: final"], 124, "Order Placer Number"),
                    ("wagon", "Observation", ["Results", "LOINC, SNOMED CT"]),
                    ("wagon", "Patient", ["NHS Number", "MRN (REM)"])])
    note(32, 206, 134, ["Matched", "to our order,", "order closed"], MATCH)

    # unsolicited: from another provider
    Y2 = 488
    track(176, 808, Y2)
    pill(190, 332, "UNBOOKED: SOMEONE ELSE'S ORDER")
    train(180, Y2, [("loco", "Report", "ORU_R01 or FHIR", "left"),
                    ("wagon", "Diagnostic Report", ["No order of ours", "Status: final"], 124, None, "No order of ours"),
                    ("wagon", "Observation", ["Results", "LOINC, SNOMED CT"]),
                    ("wagon", "Patient", ["NHS Number", "MRN (RXX)"], 124, "NHS Number")])
    note(32, 410, 134, ["Unsolicited", "matched to the", "patient only,", "reviewed by", "a clinician"], MISSING)

    footer(562, W, "Not every report answers one of our orders",
           ["After an emergency admission elsewhere, the other hospital's results can be sent on to us. They quote its orders and its MRN,",
            "not ours, so they can't close an order or join one of our spells. The NHS Number, checked against PDS, is the link:",
            "the report is filed against the patient and someone has to review it."])
    a('</svg>')
    return "\n".join(o)


# =============================================================================
# 4. Tests ordered together: the Placer Group Number
# =============================================================================
def placer_group():
    W, H = 960, 840
    begin(W, H,
          'Tests ordered together: one order train carries three Service Requests, each with its own Order Placer Number '
          'and the same Placer Group Number; three report trains come back at different times, each quoting both',
          "Tests ordered together",
          "Each test has its own Order Placer Number; the Placer Group Number says they were asked for together")

    station(24, "Hospital", "Order Placer", "EPR", y=128, h=612)
    station(808, "Laboratory", "Order Filler", "LIMS", y=128, h=612)
    note(30, 560, 116, ["Group GRP-01", "3 of 3 reports", "back: request", "complete"], MATCH)

    Y1 = 260
    track(152, 808, Y1)
    pill(170, 112, "ORDER MESSAGE TRAIN: ONE REQUEST")
    train(808 - train_width(5), Y1,
          [("wagon", "Patient", ["NHS Number", "MRN"]),
           ("wagon", "Service Request", ["Full blood count", "ORD-0001", "Group GRP-01"], 124, "Group GRP-01"),
           ("wagon", "Service Request", ["Urea, electrolytes", "ORD-0002", "Group GRP-01"], 124, "Group GRP-01"),
           ("wagon", "Service Request", ["Liver function", "ORD-0003", "Group GRP-01"], 124, "Group GRP-01"),
           ("loco", "Order", "OML_O21 or FHIR", "right")])

    pill(170, 290, "REPORT MESSAGE TRAINS: ONE PER TEST", 0.8)
    for i, (test, num, when) in enumerate([("Full blood count", "ORD-0001", "10:15"),
                                            ("Urea, electrolytes", "ORD-0002", "11:40"),
                                            ("Liver function", "ORD-0003", "14:05")]):
        y = 456 + i * 130
        track(152, 808, y)
        x0 = 160 + i * 120
        train(x0, y, [("loco", "Report", when, "left"),
                      ("wagon", "Diagnostic Report", [test, num, "Group GRP-01"], 124, "Group GRP-01"),
                      ("wagon", "Patient", ["NHS Number", "MRN"])])

    footer(752, W, "One request, a group of tests",
           ["Each report closes its own order with its Order Placer Number. The Placer Group Number tells the hospital which",
            "tests were asked for together, so it can show their results together and know when the whole request is complete."])
    a('</svg>')
    return "\n".join(o)


# =============================================================================
# 5. Reflex orders: linked by the Filler Order Number
# =============================================================================
def reflex():
    W, H = 960, 1000
    begin(W, H,
          'Reflex orders: the hospital orders a biopsy from pathology, which gives it Filler Order Number LAB-9001. '
          'Pathology reflexes a tumour panel to genomics, based on LAB-9001. Both reports come back to the hospital linked to LAB-9001 and the original order',
          "Reflex orders: one order leads to another",
          "The laboratory raises the next order itself, and links it to the original through its own Filler Order Number")

    FILL = "Filler LAB-9001"
    BASED = "Based on LAB-9001"

    # --- section A: hospital and pathology --------------------------------------
    station(24, "Hospital", "Order Placer", "EPR", y=128, h=380)
    station(808, "Pathology", "Order Filler", "LIMS", y=128, h=380)

    Y1 = 260
    track(152, 808, Y1)
    pill(170, 112, "1. ORDER")
    train(808 - train_width(3), Y1,
          [("wagon", "Patient", ["NHS Number", "MRN"]),
           ("wagon", "Service Request", ["Biopsy", "Placer ORD-0001"]),
           ("loco", "Order", "OML_O21 or FHIR", "right")])

    Y2 = 452
    track(152, 808, Y2)
    pill(170, Y2 + 30, "4. REPORTS BACK TO THE HOSPITAL", 1.0)
    train(156, Y2,
          [("loco", "Report", "ORU_R01 or FHIR", "left"),
           ("wagon", "Diagnostic Report", ["Histopathology", "Placer ORD-0001", FILL], 124, FILL),
           ("wagon", "Diagnostic Report", ["Tumour panel", BASED, "Filler GEN-7001"], 124, BASED),
           ("wagon", "Patient", ["NHS Number", "MRN"])])

    # --- section B: pathology and genomics -----------------------------------------
    a(f'<line x1="30" y1="540" x2="930" y2="540" stroke="#d8dde1" stroke-width="2"/>')
    station(24, "Pathology", "now the", "Order Placer", y=590, h=280)
    station(808, "Genomics", "Order Filler", "GLH LIMS", y=590, h=280)

    Y3 = 700
    track(152, 808, Y3)
    pill(170, 572, "2. REFLEX ORDER")
    train(808 - train_width(3), Y3,
          [("wagon", "Patient", ["NHS Number", "MRN"]),
           ("wagon", "Service Request", ["Tumour panel", "Reflex order", BASED], 124, BASED),
           ("loco", "Order", "OML_O21 or FHIR", "right")])

    Y4 = 846
    track(152, 808, Y4)
    train(156, Y4,
          [("loco", "Report", "ORU_R01 or FHIR", "left"),
           ("wagon", "Diagnostic Report", ["Tumour panel", BASED, "Filler GEN-7001"], 124, BASED),
           ("wagon", "Patient", ["NHS Number", "MRN"])])
    pill(560, Y4 - 80, "3. GENOMIC REPORT", 1.0)

    footer(892, W, "The Filler Order Number links the chain",
           ["Pathology gives the hospital's order its own number, LAB-9001. The reflex order to genomics is based on LAB-9001,",
            "and so is the genomic report. The hospital never placed the genomic order, but because both reports quote LAB-9001,",
            "it can link the genomic result back to its own order ORD-0001."])
    a('</svg>')
    return "\n".join(o)


# =============================================================================
# 6. Sub-contracted orders: the laboratory's own order to another laboratory
# =============================================================================
def subcontract():
    W, H = 960, 1000
    begin(W, H,
          'Sub-contracted orders: the hospital orders a tumour panel from laboratory A, which gives it Filler Order Number LAB-9001. '
          'Laboratory A sub-contracts the work to laboratory B (IHE ILW LAB-35), using LAB-9001 as the sub-order placer number. '
          'Laboratory B reports back to laboratory A (LAB-36), and laboratory A reports to the hospital (LAB-3)',
          "Sub-contracted orders: the work is done elsewhere",
          "The laboratory places its own order with another laboratory, and still reports to the hospital itself")

    FILL = "Filler LAB-9001"
    PLAC = "Placer LAB-9001"

    # --- section A: hospital and laboratory A --------------------------------------
    station(24, "Hospital", "Order Placer", "EPR", y=128, h=380)
    station(808, "Laboratory A", "Order Filler", "LIMS", y=128, h=380)

    Y1 = 260
    track(152, 808, Y1)
    pill(170, 112, "1. ORDER (LAB-1)")
    train(808 - train_width(3), Y1,
          [("wagon", "Patient", ["NHS Number", "MRN"]),
           ("wagon", "Service Request", ["Tumour panel", "Placer ORD-0001"]),
           ("loco", "Order", "OML_O21 or FHIR", "right")])

    Y2 = 452
    track(152, 808, Y2)
    pill(170, Y2 + 30, "4. REPORT TO THE HOSPITAL (LAB-3)", 1.0)
    train(156, Y2,
          [("loco", "Report", "ORU_R01 or FHIR", "left"),
           ("wagon", "Diagnostic Report", ["Tumour panel", "Placer ORD-0001", FILL], 124, FILL),
           ("wagon", "Patient", ["NHS Number", "MRN"])])
    note(560, 398, 236, ["Laboratory A reports,", "including laboratory B's results"], MATCH)

    # --- section B: laboratory A and laboratory B ------------------------------------
    a(f'<line x1="30" y1="540" x2="930" y2="540" stroke="#d8dde1" stroke-width="2"/>')
    station(24, "Laboratory A", "now the", "Order Placer", y=590, h=280)
    station(808, "Laboratory B", "sub-contracted", "Order Filler", y=590, h=280)

    Y3 = 700
    track(152, 808, Y3)
    pill(170, 572, "2. SUB-ORDER (ILW LAB-35)", 1.0)
    train(808 - train_width(3), Y3,
          [("wagon", "Patient", ["NHS Number", "MRN"]),
           ("wagon", "Service Request", ["Tumour panel", "Sub-order", PLAC], 124, PLAC),
           ("loco", "Order", "OML_O21 or FHIR", "right")])

    Y4 = 846
    track(152, 808, Y4)
    train(156, Y4,
          [("loco", "Report", "ORU_R01 or FHIR", "left"),
           ("wagon", "Diagnostic Report", ["Results", PLAC, "Filler SUB-5001"], 124, PLAC),
           ("wagon", "Patient", ["NHS Number", "MRN"])])
    pill(560, Y4 - 80, "3. SUB-ORDER RESULTS (ILW LAB-36)", 0.6)

    footer(892, W, "Laboratory A's Filler Order Number becomes the sub-order's placer number",
           ["Laboratory A places the sub-order under its own number, LAB-9001, so laboratory B's results come back to the right",
            "piece of work. The hospital only deals with laboratory A: its order ORD-0001 is answered by laboratory A's report,",
            "which quotes LAB-9001. Laboratory B, and its own number SUB-5001, stay inside the laboratories' loop."])
    a('</svg>')
    return "\n".join(o)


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
    else:
        print("rsvg-convert not found: PNG not regenerated")


if __name__ == "__main__":
    write(order_report(), "order_report_trains")
    write(spell(), "spell_trains")
    write(unsolicited(), "unsolicited_trains")
    write(placer_group(), "placer_group_trains")
    write(reflex(), "reflex_trains")
    write(subcontract(), "subcontract_trains")
