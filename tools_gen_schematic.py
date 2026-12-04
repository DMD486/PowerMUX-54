"""Generate schematic.svg for the PowerMUX 54 Solid State ATS (rev F, LM5050-1 + self-clearing diagnostics).

Usage: python tools_gen_schematic.py schematic.svg
"""
import sys

out_path = sys.argv[1]
W, H = 1560, 2110
parts = []
S = 'stroke="#1a1a1a" stroke-width="2" fill="none"'
BLUE = "#1d4ed8"


def add(s):
    parts.append(s)


def wire(x1, y1, x2, y2, color="#1a1a1a", w=2):
    add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{w}"/>')


def pwire(*pts, w=3.5):
    d = " ".join(f"{x},{y}" for x, y in pts)
    add(f'<polyline points="{d}" stroke="{BLUE}" stroke-width="{w}" fill="none"/>')


def dot(x, y, color="#1a1a1a"):
    add(f'<circle cx="{x}" cy="{y}" r="4.5" fill="{color}"/>')


def text(x, y, s, size=14, anchor="start", weight="normal", color="#1a1a1a"):
    add(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" '
        f'font-family="Consolas, Menlo, monospace" fill="{color}">{s}</text>')


def label(x, y, s, side="right"):
    w = 9 * len(s) + 14
    if side == "right":
        add(f'<polygon points="{x},{y} {x+8},{y-10} {x+8+w},{y-10} {x+8+w},{y+10} {x+8},{y+10}" '
            f'fill="#fef3c7" stroke="#92400e" stroke-width="1.5"/>')
        text(x + 8 + w / 2, y + 5, s, 13, "middle", color="#92400e")
    else:
        add(f'<polygon points="{x},{y} {x-8},{y-10} {x-8-w},{y-10} {x-8-w},{y+10} {x-8},{y+10}" '
            f'fill="#fef3c7" stroke="#92400e" stroke-width="1.5"/>')
        text(x - 8 - w / 2, y + 5, s, 13, "middle", color="#92400e")


def label_up(x, y, s):
    """Net label sitting above a vertical wire end at (x, y)."""
    w = 9 * len(s) + 14
    add(f'<rect x="{x - w/2}" y="{y-22}" width="{w}" height="20" fill="#fef3c7" stroke="#92400e" stroke-width="1.5"/>')
    text(x, y - 7, s, 13, "middle", color="#92400e")


def gnd(x, y):
    wire(x, y, x, y + 10)
    wire(x - 12, y + 10, x + 12, y + 10)
    wire(x - 7, y + 15, x + 7, y + 15)
    wire(x - 2, y + 20, x + 2, y + 20)


def res_v(x, y, ref, val):
    wire(x, y, x, y + 15)
    add(f'<rect x="{x-7}" y="{y+15}" width="14" height="40" {S}/>')
    wire(x, y + 55, x, y + 70)
    text(x + 12, y + 32, ref, 13, weight="bold")
    text(x + 12, y + 48, val, 12)
    return y + 70


def res_h(x, y, ref, val):
    wire(x, y, x + 15, y)
    add(f'<rect x="{x+15}" y="{y-7}" width="40" height="14" {S}/>')
    wire(x + 55, y, x + 70, y)
    text(x + 35, y - 14, ref, 13, "middle", "bold")
    text(x + 35, y + 26, val, 12, "middle")
    return x + 70


def cap_v(x, y, ref, val, polar=False):
    wire(x, y, x, y + 26)
    wire(x - 14, y + 26, x + 14, y + 26)
    if polar:
        add(f'<path d="M {x-14} {y+38} Q {x} {y+30} {x+14} {y+38}" {S}/>')
        text(x - 24, y + 24, "+", 14)
    else:
        wire(x - 14, y + 34, x + 14, y + 34)
    wire(x, y + 34, x, y + 60)
    text(x + 18, y + 26, ref, 13, weight="bold")
    text(x + 18, y + 42, val, 12)
    return y + 60


def diode_v(x, y, ref, val, kind="tvs"):
    """Diode with cathode at top (y), anode at y+60. kind = tvs | schottky."""
    wire(x, y, x, y + 20)
    if kind == "tvs":
        add(f'<polyline points="{x-16},{y+16} {x-12},{y+20} {x+12},{y+20} {x+16},{y+24}" {S}/>')
    else:
        add(f'<polyline points="{x-16},{y+24} {x-16},{y+20} {x+12},{y+20} {x+12},{y+16}" {S}/>')
    add(f'<polygon points="{x},{y+20} {x-12},{y+40} {x+12},{y+40}" {S}/>')
    wire(x, y + 40, x, y + 60)
    text(x + 18, y + 30, ref, 13, weight="bold")
    text(x + 18, y + 46, val, 12)
    return y + 60


def led_v(x, y, ref, val):
    wire(x, y, x, y + 20)
    add(f'<polygon points="{x-12},{y+20} {x+12},{y+20} {x},{y+40}" fill="#bbf7d0" stroke="#1a1a1a" stroke-width="2"/>')
    wire(x - 12, y + 40, x + 12, y + 40)
    wire(x, y + 40, x, y + 60)
    for dy in (22, 32):
        wire(x + 14, y + dy, x + 26, y + dy - 10, w=1.5)
        add(f'<polygon points="{x+26},{y+dy-10} {x+20},{y+dy-9} {x+25},{y+dy-4}" fill="#1a1a1a"/>')
    text(x + 30, y + 30, ref, 13, weight="bold")
    text(x + 30, y + 46, val, 12)
    return y + 60


def jack(x, y, ref, title, pn):
    add(f'<rect x="{x}" y="{y-30}" width="110" height="90" rx="6" fill="#f1f5f9" stroke="#1a1a1a" stroke-width="2"/>')
    text(x + 55, y - 40, ref, 14, "middle", "bold")
    text(x + 10, y + 5, "1 + (tip)", 12)
    text(x + 10, y + 45, "2 − (sleeve)", 12)
    text(x + 55, y + 78, title, 12, "middle")
    text(x + 55, y + 94, pn, 11, "middle", color="#475569")
    return x + 110


def nfet(x, y, ref, pn, gate_net):
    """N-MOSFET horizontal: S at (x,y), D at (x+120,y), G stub below with net label."""
    cx = x + 60
    pwire((x, y), (x + 40, y))
    pwire((x + 80, y), (x + 120, y))
    add(f'<line x1="{x+40}" y1="{y}" x2="{x+40}" y2="{y+18}" {S}/>')
    add(f'<line x1="{x+80}" y1="{y}" x2="{x+80}" y2="{y+18}" {S}/>')
    add(f'<line x1="{x+32}" y1="{y+18}" x2="{x+88}" y2="{y+18}" stroke="#1a1a1a" stroke-width="3"/>')
    add(f'<line x1="{x+32}" y1="{y+28}" x2="{x+88}" y2="{y+28}" {S}/>')
    wire(cx, y + 28, cx, y + 84)
    add(f'<polygon points="{x+50},{y-22} {x+50},{y-8} {x+66},{y-15}" fill="none" stroke="#64748b" stroke-width="1.5"/>')
    wire(x + 66, y - 22, x + 66, y - 8, "#64748b", 1.5)
    wire(x + 40, y - 15, x + 50, y - 15, "#64748b", 1.5)
    wire(x + 66, y - 15, x + 80, y - 15, "#64748b", 1.5)
    wire(x + 40, y - 15, x + 40, y, "#64748b", 1.5)
    wire(x + 80, y - 15, x + 80, y, "#64748b", 1.5)
    text(x + 4, y - 10, "S", 12, color="#475569")
    text(x + 108, y - 10, "D", 12, color="#475569")
    text(cx + 6, y + 50, "G", 12, color="#475569")
    text(cx, y - 52, ref, 14, "middle", "bold")
    text(cx, y - 34, pn, 11, "middle", color="#475569")
    label(cx, y + 84, gate_net)


# ------------------------------------------------------------------ frame
add(f'<rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff"/>')
add(f'<rect x="10" y="10" width="{W-20}" height="{H-20}" fill="none" stroke="#94a3b8" stroke-width="1.5"/>')
text(30, 44, "PowerMUX 54 Solid State ATS", 22, weight="bold")
text(30, 68, "54 V dual-input ideal-diode OR, up to 3.9 A · 2× LM5050-1 + 2× N-MOSFET · self-clearing diagnostics · rev F", 14, color="#475569")
text(W - 30, 44, "Blue = power path (≥5 mm pours, 1 oz)", 13, "end", color=BLUE)
text(W - 30, 64, "Yellow flags = net labels (same name = connected)", 13, "end", color="#92400e")


# ------------------------------------------------------------------ input channels
def channel(y, jref, cref, tvsref, schref, bref, qref, net, gate, title):
    xj = jack(40, y, jref, title, "DC-005-5A-2.0")
    wire(xj, y + 40, xj + 20, y + 40)
    gnd(xj + 20, y + 40)
    node = xj + 60
    pwire((xj, y), (node, y))
    dot(node, y, BLUE)
    label_up(node, y - 30, net)
    wire(node, y - 30, node, y)
    xs = [node + 50, node + 160, node + 270]
    xq = node + 470
    pwire((node, y), (xq, y))
    for xx in xs:
        dot(xx, y, BLUE)
    gnd(xs[0], cap_v(xs[0], y, cref, "100nF 100V"))
    gnd(xs[1], diode_v(xs[1], y, tvsref, "SMAJ58A", "tvs"))
    gnd(xs[2], diode_v(xs[2], y, schref, "SS210", "schottky"))
    text(xs[2], y + 108, "IN-pin clamp,", 11, "middle", color="#475569")
    text(xs[2], y + 122, "next to U pin 4", 11, "middle", color="#475569")
    text(node + 385, y + 84, "105k detector divider", 11, "middle", color="#475569")
    text(node + 385, y + 98, "also bleeds this node", 11, "middle", color="#475569")
    nfet(xq, y, qref, "BSC070N10NS3G", gate)
    return xq + 120


ya, yb = 170, 410
dA = channel(ya, "J1", "C1", "D1", "D4", "R1", "Q1", "VIN_A", "GATE1", "Input A")
dB = channel(yb, "J2", "C2", "D2", "D5", "R2", "Q2", "VIN_B", "GATE2", "Input B")

# ------------------------------------------------------------------ OUT bus
xbus = dA + 40
pwire((dA, ya), (xbus, ya), (xbus, yb), (dB, yb))
dot(xbus, ya, BLUE)
dot(xbus, yb, BLUE)
pwire((xbus, ya), (1340, ya))
xl = xbus + 25
label_up(xl, ya - 30, "VOUT")
wire(xl, ya - 30, xl, ya)
dot(xl, ya, BLUE)
xc3, xc4, xd3 = xbus + 90, xbus + 200, xbus + 310
for xx in (xc3, xc4, xd3):
    dot(xx, ya, BLUE)
gnd(xc3, cap_v(xc3, ya, "C3/13/14", "3×100nF"))
gnd(xc4, cap_v(xc4, ya, "C4", "22uF 100V", polar=True))
gnd(xd3, diode_v(xd3, ya, "D3", "SMAJ58A", "tvs"))
text(xc4, ya + 108, "DNP (optional,", 11, "middle", color="#475569")
text(xc4, ya + 122, "6.3 mm SMD hybrid)", 11, "middle", color="#475569")

add(f'<rect x="1340" y="{ya-30}" width="120" height="90" rx="6" fill="#f1f5f9" stroke="#1a1a1a" stroke-width="2"/>')
text(1400, ya - 40, "J3 / J5", 14, "middle", "bold")
text(1350, ya + 5, "1 + OUT", 12)
text(1350, ya + 45, "2 − OUT", 12)
text(1400, ya + 78, "J3 pigtail pads", 11, "middle", color="#475569")
text(1400, ya + 94, "J5 DC-005 jack", 11, "middle", color="#475569")
wire(1340, ya + 40, 1320, ya + 40)
gnd(1320, ya + 40)


# ------------------------------------------------------------------ controllers
def controller(x, y, ref, in_net, gate_net, rref, cref):
    """LM5050-1 box at (x,y) 170x150. Left: VS, GND, OFF. Right: OUT, GATE, IN."""
    w, h = 170, 150
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#eef2ff" stroke="#1a1a1a" stroke-width="2.5"/>')
    text(x + w / 2, y - 30, ref, 15, "middle", "bold")
    text(x + w / 2, y - 12, "LM5050MKX-1 (SOT-23-6)", 11, "middle", color="#475569")
    ys = [y + 35, y + 75, y + 115]
    for (pin, name), py in zip([(1, "VS"), (2, "GND"), (3, "OFF")], ys):
        wire(x - 30, py, x, py)
        text(x + 8, py + 5, name, 13)
        text(x - 15, py - 6, str(pin), 11, "middle", color="#475569")
    for (pin, name, net), py in zip([(6, "OUT", "VOUT"), (5, "GATE", gate_net), (4, "IN", in_net)], ys):
        wire(x + w, py, x + w + 30, py)
        text(x + w - 8, py + 5, name, 13, "end")
        text(x + w + 15, py - 6, str(pin), 11, "middle", color="#475569")
        label(x + w + 30, py, net)
    # GND and OFF tied to ground
    gx = x - 30
    wire(gx, ys[1], gx, ys[2])
    dot(gx, ys[1])
    gnd(gx, ys[2])
    # VS filter: VOUT -> R (100R) -> VS node -> C to GND
    vs_x = x - 30
    wire(vs_x, ys[0], vs_x - 30, ys[0])
    node = vs_x - 30
    dot(node, ys[0])
    wire(node, ys[0], node, ys[0] - 40)
    rx = node - 70
    res_h(rx, ys[0] - 40, rref, "100R")
    label(rx, ys[0] - 40, "VOUT", "left")
    # C from the VS node to ground, offset left of the node
    cx = node - 60
    wire(node, ys[0], cx, ys[0])
    dot(cx, ys[0])
    gnd(cx, cap_v(cx, ys[0], cref, "100nF"))


controller(260, 660, "U1", "VIN_A", "GATE1", "R6", "C5")
controller(780, 660, "U2", "VIN_B", "GATE2", "R7", "C6")
text(600, 880, "VS fed from VOUT so both controllers stay powered and actively hold an idle MOSFET off.", 12, "middle", color="#475569")
text(600, 896, "OFF tied to GND = always enabled.", 12, "middle", color="#475569")


# ------------------------------------------------------------------ rev E helpers
def nfet_v(x, y, ref, pn, gate_net):
    """Small N-MOSFET, drain at (x,y) top, source at (x,y+70), gate label on the left."""
    wire(x, y, x, y + 24)
    wire(x - 8, y + 24, x, y + 24)
    wire(x - 8, y + 46, x, y + 46)
    add(f'<line x1="{x-8}" y1="{y+18}" x2="{x-8}" y2="{y+52}" stroke="#1a1a1a" stroke-width="3"/>')
    add(f'<line x1="{x-16}" y1="{y+22}" x2="{x-16}" y2="{y+48}" {S}/>')
    wire(x - 40, y + 35, x - 16, y + 35)
    wire(x, y + 46, x, y + 70)
    add(f'<polygon points="{x-7},{y+46} {x-1},{y+42} {x-1},{y+50}" fill="#1a1a1a"/>')
    text(x + 8, y + 32, ref, 13, weight="bold")
    text(x + 8, y + 48, pn, 11, color="#475569")
    label(x - 40, y + 35, gate_net, "left")
    return y + 70


def diode_h(x, y, ref, val):
    """Small signal diode, anode left at x, cathode right at x+60."""
    wire(x, y, x + 20, y)
    add(f'<polygon points="{x+20},{y-10} {x+20},{y+10} {x+38},{y}" {S}/>')
    wire(x + 38, y - 10, x + 38, y + 10)
    wire(x + 38, y, x + 60, y)
    text(x + 30, y - 16, ref, 13, "middle", "bold")
    text(x + 30, y + 26, val, 11, "middle")
    return x + 60


def switch_v(x, y, ref, val):
    """Push button between (x,y) and (x,y+60)."""
    wire(x, y, x, y + 18)
    add(f'<circle cx="{x}" cy="{y+21}" r="3" {S}/>')
    add(f'<circle cx="{x}" cy="{y+41}" r="3" {S}/>')
    wire(x, y + 44, x, y + 60)
    wire(x - 12, y + 16, x - 12, y + 46)
    wire(x - 12, y + 31, x - 22, y + 31)
    wire(x - 22, y + 24, x - 22, y + 38)
    text(x + 10, y + 30, ref, 13, weight="bold")
    text(x + 10, y + 46, val, 11)
    return y + 60


def shuntref_v(x, y, ref, val):
    """TL431-style shunt reference, cathode at top (y), anode at y+60, REF tied to cathode."""
    wire(x, y, x, y + 20)
    add(f'<polyline points="{x-12},{y+20} {x+12},{y+20} {x+12},{y+16}" {S}/>')
    add(f'<polygon points="{x},{y+20} {x-12},{y+40} {x+12},{y+40}" {S}/>')
    wire(x, y + 40, x, y + 60)
    wire(x - 6, y + 30, x - 22, y + 30, w=1.5)
    wire(x - 22, y + 30, x - 22, y + 8, w=1.5)
    wire(x - 22, y + 8, x, y + 8, w=1.5)
    text(x + 18, y + 30, ref, 13, weight="bold")
    text(x + 18, y + 46, val, 11)
    return y + 60


def ic_box(x, y, w, h, ref, pn, left, right):
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#eef2ff" stroke="#1a1a1a" stroke-width="2.5"/>')
    text(x + w / 2, y - 26, ref, 15, "middle", "bold")
    text(x + w / 2, y - 9, pn, 11, "middle", color="#475569")
    step = h / (len(left) + 1)
    for i, (pin, name, net) in enumerate(left):
        py = y + step * (i + 1)
        wire(x - 30, py, x, py)
        text(x + 8, py + 5, name, 13)
        text(x - 15, py - 6, str(pin), 11, "middle", color="#475569")
        label(x - 30, py, net, "left")
    step = h / (len(right) + 1)
    for i, (pin, name, net) in enumerate(right):
        py = y + step * (i + 1)
        wire(x + w, py, x + w + 30, py)
        text(x + w - 8, py + 5, name, 13, "end")
        text(x + w + 15, py - 6, str(pin), 11, "middle", color="#475569")
        if net == "GND":
            gnd(x + w + 30, py)
        else:
            label(x + w + 30, py, net)


# ------------------------------------------------------------------ status LEDs (top right)
text(1300, 610, "Green LEDs", 15, "middle", "bold")
for x, rref, dref, iso, det, title in ((1120, "R3", "D6", "D11", "DETA", "Input A OK"),
                                       (1300, "R4", "D7", "D12", "DETB", "Input B OK")):
    label_up(x, 660, "RAIL")
    yr = res_v(x, 660, rref, "6.8k")
    yn = yr + 34
    wire(x, yr, x, yn + 34)
    dot(x, yn)
    xd = diode_h(x, yn, iso, "1N4148W")
    label(xd, yn, det)
    yl = led_v(x, yn + 34, dref, "KT-0805G")
    gnd(x, yl)
    text(x, yl + 48, title, 13, "middle", "bold")
label_up(1480, 660, "VOUT")
yl = led_v(1480, res_v(1480, 660, "R5", "47k"), "D8", "")
gnd(1480, yl)
text(1480, yl + 48, "Output", 13, "middle", "bold")

# ------------------------------------------------------------------ redundancy-lost detector
Y0 = 960
add(f'<line x1="30" y1="{Y0-30}" x2="{W-30}" y2="{Y0-30}" stroke="#94a3b8" stroke-width="1.5" stroke-dasharray="6 6"/>')
text(30, Y0, "Diagnostics: per-input ≥ 49 V detectors, flashing red LED and alarm contact (all self-clearing)", 17, weight="bold")


def detector(x0, y0, vin, sen, det, rt, rb1, rb2, rh, rpu, cf, with_switch, title):
    text(x0, y0 - 40, title, 14, weight="bold", color=BLUE)
    xa = x0 + 30
    label_up(xa, y0, vin)
    yn = res_v(xa, y0, rt, "100k")
    dot(xa, yn)
    wire(xa, yn, xa + 20, yn)
    label(xa + 20, yn, sen)
    y2 = res_v(xa, yn, rb1, "5.1k")
    gnd(xa, res_v(xa, y2, rb2, "200R"))
    label_up(x0 + 190, y0, sen)
    gnd(x0 + 190, cap_v(x0 + 190, y0, cf, "1uF 50V"))
    xr = x0 + 300
    if with_switch:
        label_up(x0 + 300, y0, sen)
        gnd(x0 + 300, switch_v(x0 + 300, y0, "SW1", "TEST"))
        xr = x0 + 400
    label_up(xr, y0, "RAIL")
    yp = res_v(xr, y0, rpu, "47k")
    wire(xr, yp, xr + 20, yp)
    label(xr + 20, yp, det)
    label(x0 + 210, y0 + 240, det, "left")
    xe = res_h(x0 + 210, y0 + 240, rh, "1M")
    label(xe, y0 + 240, sen)


detector(40, Y0 + 80, "VIN_A", "SENA", "DETA", "R22", "R23", "R24", "R25", "R26", "C11", True, "Input A detector")
detector(600, Y0 + 80, "VIN_B", "SENB", "DETB", "R27", "R28", "R29", "R30", "R31", "C12", False, "Input B detector")

ic_box(1120, Y0 + 80, 170, 170, "U5", "LM393DR2G (SOIC-8)",
       [(3, "IN+A", "SENA"), (2, "IN−A", "REF"), (5, "IN+B", "SENB"), (6, "IN−B", "REF")],
       [(8, "VCC", "RAIL"), (1, "OUTA", "DETA"), (7, "OUTB", "DETB"), (4, "GND", "GND")])
label_up(1460, Y0 + 80, "RAIL")
yn = res_v(1460, Y0 + 80, "R21", "3.3k")
dot(1460, yn)
wire(1460, yn, 1440, yn)
label(1440, yn, "REF", "left")
gnd(1460, shuntref_v(1460, yn, "U6", "CJ431"))
text(1460, yn + 100, "2.495 V reference", 11, "middle", color="#475569")

# Row 2: logic rail, FAULT_OK, U3
Y1 = Y0 + 430
text(40, Y1 - 40, "Logic rail ≈ 8 V", 14, weight="bold", color=BLUE)
label_up(70, Y1, "VOUT")
yn = res_v(70, Y1, "R10", "1M")
dot(70, yn)
wire(70, yn, 90, yn)
label(90, yn, "G3")
gnd(70, res_v(70, yn, "R11", "220k"))
for xx, r in ((260, "R8"), (340, "R9")):
    label_up(xx, Y1, "VOUT")
    res_v(xx, Y1, r, "10k 1206")
wire(260, Y1 + 70, 340, Y1 + 70)
dot(300, Y1 + 70)
wire(300, Y1 + 70, 300, Y1 + 90)
ys = nfet_v(300, Y1 + 90, "Q3", "BSS123", "G3")
dot(300, ys)
wire(300, ys, 390, ys)
dot(350, ys)
gnd(350, cap_v(350, ys, "C7", "1uF 50V"))
label(390, ys, "RAIL")

text(560, Y1 - 40, "Fault line (high = both inputs OK)", 14, weight="bold", color=BLUE)
label_up(580, Y1, "RAIL")
yn = res_v(580, Y1, "R32", "47k")
dot(580, yn)
wire(580, yn, 600, yn)
label(600, yn, "FAULT_OK")
for i, (d, net) in enumerate((("D13", "DETA"), ("D14", "DETB"), ("D15", "CT"))):
    yy = Y1 + 140 + i * 70
    label(760, yy, "FAULT_OK", "left")
    xd = diode_h(760, yy, d, "1N4148W")
    label(xd, yy, net)

ic_box(1060, Y1 + 20, 170, 170, "U3", "LM393DR2G (SOIC-8)",
       [(3, "IN+A", "NODE_F"), (2, "IN−A", "CT"), (5, "IN+B", "REF"), (6, "IN−B", "FAULT_OK")],
       [(8, "VCC", "RAIL"), (1, "OUTA", "OUTA"), (7, "OUTB", "OUTB"), (4, "GND", "GND")])
for xx, c in ((1380, "C8"), (1460, "C10")):
    label_up(xx, Y1, "RAIL")
    gnd(xx, cap_v(xx, Y1, c, "100nF"))
text(1420, Y1 + 110, "C8 at U3 pin 8", 11, "middle", color="#475569")
text(1420, Y1 + 124, "C10 at U5 pin 8", 11, "middle", color="#475569")

# Row 3: oscillator, red LED, alarm
Y2 = Y0 + 780
text(40, Y2 - 40, "U3A oscillator (≈1.3 Hz, 0.14 s flash)", 14, weight="bold", color=BLUE)
label_up(70, Y2, "RAIL")
yo = res_v(70, Y2, "R12", "47k")
wire(70, yo, 90, yo)
label(90, yo, "OUTA")
label_up(200, Y2, "RAIL")
yn = res_v(200, Y2, "R13", "100k")
dot(200, yn)
wire(200, yn, 220, yn)
label(220, yn, "NODE_F")
gnd(200, res_v(200, yn, "R14", "100k"))
label(420, Y2 + 10, "OUTA", "left")
xe = res_h(420, Y2 + 10, "R15", "100k")
label(xe, Y2 + 10, "NODE_F")
label(420, Y2 + 90, "OUTA", "left")
xe = res_h(420, Y2 + 90, "R16", "1M")
wire(xe, Y2 + 90, xe + 60, Y2 + 90)
label(xe + 60, Y2 + 90, "CT")
label(420, Y2 + 170, "OUTA", "left")
xd = diode_h(420, Y2 + 170, "D9", "1N4148W")
xe = res_h(xd, Y2 + 170, "R17", "150k")
label(xe, Y2 + 170, "CT")
label_up(760, Y2, "CT")
gnd(760, cap_v(760, Y2, "C9", "1uF 50V"))

text(980, Y2 - 40, "Red LED", 14, weight="bold", color=BLUE)
label_up(1010, Y2, "VOUT")
y1 = res_v(1010, Y2, "R19", "4.7k 1206")
y2 = res_v(1010, y1, "R20", "4.7k 1206")
y3 = led_v(1010, y2, "D10", "KT-0603R")
add(f'<polygon points="{1010-12},{y2+20} {1010+12},{y2+20} {1010},{y2+40}" fill="#fca5a5" stroke="#1a1a1a" stroke-width="2"/>')
gnd(1010, nfet_v(1010, y3, "Q4", "BSS123", "OUTA"))

text(1220, Y2 - 40, "Alarm contact (isolated)", 14, weight="bold", color=BLUE)
label_up(1250, Y2, "RAIL")
ya = res_v(1250, Y2, "R18", "3.3k")
bx, by = 1240, ya + 10
add(f'<rect x="{bx}" y="{by}" width="110" height="110" rx="4" fill="#f8fafc" stroke="#1a1a1a" stroke-width="2"/>')
text(bx + 55, by + 128, "U4 EL817S1(C)", 12, "middle", "bold")
wire(1250, ya, 1250, by)
text(bx + 14, by + 22, "1 A", 11, color="#475569")
text(bx + 14, by + 104, "2 K", 11, color="#475569")
text(bx + 72, by + 22, "4 C", 11, color="#475569")
text(bx + 72, by + 104, "3 E", 11, color="#475569")
add(f'<polygon points="{bx+28},{by+45} {bx+48},{by+45} {bx+38},{by+62}" fill="#fca5a5" stroke="#1a1a1a" stroke-width="1.5"/>')
wire(bx + 28, by + 62, bx + 48, by + 62, w=1.5)
wire(bx + 38, by + 30, bx + 38, by + 45, w=1.5)
wire(bx + 38, by + 62, bx + 38, by + 85, w=1.5)
wire(bx + 10, by + 30, bx + 38, by + 30, w=1.5)
wire(bx + 10, by + 85, bx + 38, by + 85, w=1.5)
wire(bx + 10, by, bx + 10, by + 30, w=1.5)
wire(bx + 70, by + 30, bx + 110, by + 30, w=1.5)
wire(bx + 70, by + 85, bx + 110, by + 85, w=1.5)
wire(bx + 70, by + 30, bx + 70, by + 85, w=1.5)
for dy in (48, 60):
    wire(bx + 52, by + dy, bx + 64, by + dy, w=1.2)
wire(bx + 10, by + 85, bx + 10, by + 150)
label(bx + 10, by + 150, "OUTB", "left")
jx = 1420
add(f'<rect x="{jx}" y="{by+5}" width="80" height="100" rx="6" fill="#f1f5f9" stroke="#1a1a1a" stroke-width="2"/>')
text(jx + 40, by - 2, "J4", 14, "middle", "bold")
text(jx + 8, by + 34, "1 C", 12)
text(jx + 8, by + 89, "2 E", 12)
wire(bx + 110, by + 30, jx, by + 30)
wire(bx + 110, by + 85, jx, by + 85)
text(jx + 40, by + 122, "KF301-5.0-2P", 11, "middle", color="#475569")
text(jx + 40, by + 136, "closed = OK", 11, "middle", "bold", color="#15803d")
text(jx + 40, by + 150, "open = ALARM", 11, "middle", "bold", color="#b91c1c")

NY = Y0 + 1110
notes = [
    "Both inputs ≥ 49 V: U5 outputs high → green A/B lit, FAULT_OK high → pulls CT high via D15 (U3A stopped, red off); U3B out low → U4 on → J4 closed.",
    "Either input below 49 V or missing: that U5 output goes low → its green LED off, FAULT_OK pulled low → U3A oscillates (red flashes); U3B out off → U4 off → J4 open.",
    "Input recovers above ~49.8 V: everything clears by itself. Hold SW1 to simulate input A failing. Board unpowered → J4 open (fail-safe).",
]
for i, n in enumerate(notes):
    text(30, NY + 18 * i, n, 12, color="#475569")

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">\n'
       + "\n".join(parts) + "\n</svg>\n")
with open(out_path, "w", encoding="utf-8", newline="\n") as f:
    f.write(svg)
print("wrote", out_path, len(svg))
