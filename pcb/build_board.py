"""Build the PowerMUX 54 Solid State ATS board, rev F (placement, nets, outline, holes, power pours, silkscreen).

Run with KiCad's own Python:
  "%LOCALAPPDATA%\\Programs\\KiCad\\10.0\\bin\\python.exe" build_board.py
Re-running it gives a fresh, unrouted board; the routing scripts are listed in pcb/README.md.

Rev F layout: 72 x 58.5 mm. Inputs on the rear edge, outputs (pigtail pads, output DC jack, alarm contact) on the
front edge. Tallest parts: DC jacks 11.0 mm, KF301 10.0 mm, no tall capacitor (C4 is an optional, unpopulated 6.3 x 10 mm SMD footprint).
"""
import os
import pcbnew

import back_silk

HERE = os.path.dirname(os.path.abspath(__file__))
KLIB = os.path.join(os.environ.get("LOCALAPPDATA", ""), r"Programs\KiCad\10.0\share\kicad\footprints")
OUT = os.path.join(HERE, "powermux54.kicad_pcb")

W, H, R = 72.0, 58.5, 3.0           # board size (mm) and corner radius
HOLES = [(3.5, 3.5), (W - 3.5, 3.5), (3.5, H - 3.5), (W - 3.5, H - 3.5)]

mm = pcbnew.FromMM
V = lambda x, y: pcbnew.VECTOR2I(mm(x), mm(y))

board = pcbnew.CreateEmptyBoard()
ds = board.GetDesignSettings()
try:
    nc = ds.m_NetSettings.GetDefaultNetclass()
    nc.SetClearance(mm(0.2)); nc.SetTrackWidth(mm(0.25)); nc.SetViaDiameter(mm(0.6)); nc.SetViaDrill(mm(0.3))
except Exception as e:  # API differs between versions; defaults are fine
    print("netclass defaults not set:", e)
ds.m_TrackMinWidth = mm(0.15)
ds.m_MinClearance = mm(0.15)
ds.m_ViasMinSize = mm(0.5)
ds.m_MinThroughDrill = mm(0.3)

LIB = {
    "TDSON": ("Package_TO_SOT_SMD", "TDSON-8-1"), "SOT236": ("Package_TO_SOT_SMD", "SOT-23-6"),
    "SOT23": ("Package_TO_SOT_SMD", "SOT-23"), "SOIC8": ("Package_SO", "SOIC-8_3.9x4.9mm_P1.27mm"),
    "OPTO": ("Package_DIP", "SMDIP-4_W9.53mm"), "SW": ("Button_Switch_SMD", "SW_Push_1P1T_XKB_TS-1187A"),
    "SMA": ("Diode_SMD", "D_SMA"), "SOD123": ("Diode_SMD", "D_SOD-123"),
    "R0805": ("Resistor_SMD", "R_0805_2012Metric"), "R1206": ("Resistor_SMD", "R_1206_3216Metric"),
    "C0805": ("Capacitor_SMD", "C_0805_2012Metric"),
    "LED0805": ("LED_SMD", "LED_0805_2012Metric"), "LED0603": ("LED_SMD", "LED_0603_1608Metric"),
    "HOLE": ("MountingHole", "MountingHole_3.2mm_M3"), "TP": ("TestPoint", "TestPoint_Pad_D1.5mm"),
    "JACK": (None, "DC-005-5A-2.0_XKB"), "KF301": (None, "KF301-5.0-2P"),
    "CPSMD": ("Capacitor_SMD", "CP_Elec_6.3x9.9"), "PIGTAIL": (None, "Pigtail_2x_18AWG_StrainRelief"),
}

# ref: (footprint key, value, x, y, rotation)   rotation in KiCad degrees (CCW positive); y grows toward the front
P = {
    # rear edge: inputs
    "J1": ("JACK", "DC-005-5A-2.0 IN A", 13.5, -1.5, 0), "J2": ("JACK", "DC-005-5A-2.0 IN B", 58.5, -1.5, 0),
    # channel A
    "C1": ("C0805", "100nF 100V", 4.0, 12.6, 90), "D4": ("SMA", "SS210", 5.6, 16.2, 0),
    "D1": ("SMA", "SMAJ58A", 5.6, 19.8, 0), "R22": ("R0805", "100k", 4.8, 25.6, 0),
    "Q1": ("TDSON", "BSC070N10NS3G", 14, 21, 0), "U1": ("SOT236", "LM5050-1", 11.1, 26.0, 90),
    "C5": ("C0805", "100nF 100V", 8.0, 28.4, 90), "R6": ("R0805", "100R", 8.0, 32.0, 90),
    # channel B (mirror of A about x = 36)
    "C2": ("C0805", "100nF 100V", 68.0, 12.6, 90), "D5": ("SMA", "SS210", 66.4, 16.2, 180),
    "D2": ("SMA", "SMAJ58A", 66.4, 19.8, 180), "R27": ("R0805", "100k", 67.2, 25.6, 180),
    "Q2": ("TDSON", "BSC070N10NS3G", 58, 21, 180), "U2": ("SOT236", "LM5050-1", 60.5, 27.8, 180),
    "C6": ("C0805", "100nF 100V", 64.0, 28.4, 90), "R7": ("R0805", "100R", 64.0, 32.0, 90),
    # output stage (rear middle, on the VOUT pour)
    "D3": ("SMA", "SMAJ58A", 24.0, 13.2, 90), "C3": ("C0805", "100nF 100V", 28.0, 13.8, 90),
    "C13": ("C0805", "100nF 100V", 31.0, 13.8, 90), "C4": ("CPSMD", "DNP opt. 22uF 100V", 47.5, 11.2, 90),
    "C14": ("C0805", "100nF 100V", 20.4, 41.5, 180),
    # front edge: outputs
    "J3": ("PIGTAIL", "Pigtail OUT", 10, 54.0, 0), "J5": ("JACK", "DC-005-5A-2.0 OUT", 25.5, 60.0, 180),
    "J4": ("KF301", "KF301 ALARM", 62, 54.4, 180), "U4": ("OPTO", "EL817S1(C)", 60.5, 42.5, 270),
    "R18": ("R0805", "3.3k", 66, 39.5, 90),
    # row 1: VOUT-fed resistors
    "R8": ("R1206", "10k", 32.5, 26.5, 0), "R9": ("R1206", "10k", 38, 26.5, 180), "R10": ("R0805", "1M", 42.5, 26.5, 0),
    "R19": ("R1206", "4.7k", 47, 26.5, 0), "R20": ("R1206", "4.7k", 52.5, 26.5, 0),
    # row 2: logic rail, reference
    "Q3": ("SOT23", "BSS123", 32, 30.3, 0), "C7": ("C0805", "1uF 50V", 35.4, 30.3, 90), "R11": ("R0805", "220k", 38.4, 30.3, 90),
    "C10": ("C0805", "100nF", 41.4, 30.3, 90), "U6": ("SOT23", "CJ431", 45.0, 30.3, 0), "R21": ("R0805", "3.3k", 48.6, 30.3, 90),
    # row 3: comparators
    "U5": ("SOIC8", "LM393", 35, 36.8, 0), "U3": ("SOIC8", "LM393", 47, 36.8, 0), "C8": ("C0805", "100nF", 52.5, 35.8, 90),
    # rows 4-7
    "C11": ("C0805", "1uF 50V", 34.5, 42.4, 0), "C12": ("C0805", "1uF 50V", 39, 42.4, 0),
    "R25": ("R0805", "1M", 43.5, 42.4, 0), "R30": ("R0805", "1M", 48, 42.4, 0), "R32": ("R0805", "47k", 52, 42.4, 0),
    "R26": ("R0805", "47k", 34.5, 45.9, 0), "R31": ("R0805", "47k", 39, 45.9, 0),
    "D13": ("SOD123", "1N4148W", 44, 45.9, 0), "D14": ("SOD123", "1N4148W", 49.5, 45.9, 0),
    "D15": ("SOD123", "1N4148W", 35.5, 49.3, 0), "D9": ("SOD123", "1N4148W", 41, 49.3, 0),
    "C9": ("C0805", "1uF 50V", 45.5, 49.3, 0), "R17": ("R0805", "150k", 49.5, 49.3, 0),
    "R12": ("R0805", "47k", 33.5, 52.6, 0), "R13": ("R0805", "100k", 37, 52.6, 0), "R14": ("R0805", "100k", 40.5, 52.6, 0),
    "R15": ("R0805", "100k", 44, 52.6, 0), "R16": ("R0805", "1M", 47.5, 52.6, 0), "Q4": ("SOT23", "BSS123", 51.5, 52.6, 0),
    # status LEDs (front row)
    "D6": ("LED0805", "green A OK", 33.6, 55.3, 0), "D7": ("LED0805", "green B OK", 38.4, 55.3, 0),
    "D8": ("LED0805", "green OUT", 43.2, 55.3, 0), "D10": ("LED0603", "red ALARM", 48.0, 55.3, 180),
    # bring-up test pads (copper only)
    "TP1": ("TP", "VOUT", 24.0, 32.0, 0), "TP2": ("TP", "RAIL", 55.5, 31.0, 0),
    "TP3": ("TP", "REF", 51.8, 31.2, 0), "TP4": ("TP", "GND", 17.4, 42.0, 0),
    # left zone: dividers, LED drivers, test button
    "R23": ("R0805", "5.1k", 3.9, 35.2, 0), "R28": ("R0805", "5.1k", 7.7, 35.2, 0), "R3": ("R0805", "6.8k", 11.5, 35.2, 0),
    "D11": ("SOD123", "1N4148W", 16.0, 35.2, 0),
    "R24": ("R0805", "200R", 3.9, 38.0, 0), "R29": ("R0805", "200R", 7.7, 38.0, 0), "R4": ("R0805", "6.8k", 11.5, 38.0, 0),
    "D12": ("SOD123", "1N4148W", 16.0, 38.1, 0),
    "R5": ("R0805", "47k", 3.9, 40.8, 0), "SW1": ("SW", "TS-1187A TEST", 12.0, 44.2, 0),
}
HIDE_REF = {"TP1", "TP2", "TP3", "TP4",   # test pads carry their own net labels
            "D6", "D7", "D8", "D10"}   # LEDs: no room for a designator; the A OK / B OK / OUT / ALM labels identify them

fps = {}
for ref, (key, val, x, y, rot) in P.items():
    lib, name = LIB[key]
    path = os.path.join(HERE, "ucg_parts.pretty") if lib is None else os.path.join(KLIB, lib + ".pretty")
    fp = pcbnew.FootprintLoad(path, name)
    if fp is None:
        raise SystemExit(f"footprint not found: {path} {name}")
    fp.SetReference(ref)
    fp.SetValue(val)
    fp.SetPosition(V(x, y))
    fp.SetOrientationDegrees(rot)
    if ref in HIDE_REF:
        fp.Reference().SetVisible(False)
    if ref == "C4":
        for setter in ("SetDNP", "SetExcludedFromBOM", "SetExcludedFromPosFiles"):
            try:
                getattr(fp, setter)(True)
            except Exception:
                pass
    board.Add(fp)
    fps[ref] = fp

for i, (x, y) in enumerate(HOLES, 1):
    lib, name = LIB["HOLE"]
    fp = pcbnew.FootprintLoad(os.path.join(KLIB, lib + ".pretty"), name)
    fp.SetReference(f"H{i}")
    fp.Reference().SetVisible(False)
    fp.SetValue("M3")
    fp.SetPosition(V(x, y))
    board.Add(fp)

S = ("1", "2", "3")  # TDSON source pads
NETS = {
    "VIN_A": [("J1", "1"), ("C1", "1"), ("D1", "1"), ("D4", "1"), ("R22", "1"), *[("Q1", s) for s in S], ("U1", "4")],
    "VIN_B": [("J2", "1"), ("C2", "1"), ("D2", "1"), ("D5", "1"), ("R27", "1"), *[("Q2", s) for s in S], ("U2", "4")],
    "GATE1": [("Q1", "4"), ("U1", "5")], "GATE2": [("Q2", "4"), ("U2", "5")],
    "VS1": [("R6", "2"), ("C5", "1"), ("U1", "1")], "VS2": [("R7", "2"), ("C6", "1"), ("U2", "1")],
    "VOUT": [("Q1", "5"), ("Q2", "5"), ("U1", "6"), ("U2", "6"), ("R6", "1"), ("R7", "1"), ("C3", "1"), ("C4", "1"),
             ("D3", "1"), ("J3", "1"), ("J5", "1"), ("C13", "1"), ("C14", "1"), ("TP1", "1"), ("R5", "1"), ("R8", "1"), ("R9", "1"), ("R10", "1"), ("R19", "1")],
    "Q3D": [("R8", "2"), ("R9", "2"), ("Q3", "3")], "G3": [("R10", "2"), ("R11", "1"), ("Q3", "1")],
    "RAIL": [("Q3", "2"), ("C7", "1"), ("C8", "1"), ("C10", "1"), ("U3", "8"), ("U5", "8"), ("R3", "1"), ("R4", "1"),
             ("R12", "1"), ("R13", "1"), ("R18", "1"), ("R21", "1"), ("R26", "1"), ("R31", "1"), ("R32", "1"), ("TP2", "1")],
    "REF": [("R21", "2"), ("U6", "1"), ("U6", "2"), ("U5", "2"), ("U5", "6"), ("U3", "5"), ("TP3", "1")],
    "SENA": [("R22", "2"), ("R23", "1"), ("R25", "2"), ("C11", "1"), ("SW1", "1"), ("U5", "3")],
    "SENA_LO": [("R23", "2"), ("R24", "1")],
    "SENB": [("R27", "2"), ("R28", "1"), ("R30", "2"), ("C12", "1"), ("U5", "5")],
    "SENB_LO": [("R28", "2"), ("R29", "1")],
    "DETA": [("U5", "1"), ("R26", "2"), ("R25", "1"), ("D11", "1"), ("D13", "1")],
    "DETB": [("U5", "7"), ("R31", "2"), ("R30", "1"), ("D12", "1"), ("D14", "1")],
    "LEDA": [("R3", "2"), ("D6", "2"), ("D11", "2")], "LEDB": [("R4", "2"), ("D7", "2"), ("D12", "2")],
    "LED_OUT": [("R5", "2"), ("D8", "2")],
    "FAULT_OK": [("R32", "2"), ("D13", "2"), ("D14", "2"), ("D15", "2"), ("U3", "6")],
    "NODE_F": [("U3", "3"), ("R13", "2"), ("R14", "1"), ("R15", "2")],
    "OUTA": [("U3", "1"), ("R12", "2"), ("R15", "1"), ("R16", "1"), ("D9", "2"), ("Q4", "1")],
    "CT": [("U3", "2"), ("R16", "2"), ("R17", "2"), ("C9", "1"), ("D15", "1")],
    "D9K": [("D9", "1"), ("R17", "1")], "OUTB": [("U3", "7"), ("U4", "2")], "OPTO_A": [("R18", "2"), ("U4", "1")],
    "LEDR1": [("R19", "2"), ("R20", "1")], "LEDR2": [("R20", "2"), ("D10", "2")], "LEDR_K": [("D10", "1"), ("Q4", "3")],
    "ALM_C": [("U4", "4"), ("J4", "1")], "ALM_E": [("U4", "3"), ("J4", "2")],
    "GND": [("J1", "2"), ("J2", "2"), ("J3", "2"), ("J5", "2"), ("C1", "2"), ("C2", "2"), ("C3", "2"), ("C4", "2"), ("C5", "2"),
            ("C6", "2"), ("C7", "2"), ("C8", "2"), ("C9", "2"), ("C10", "2"), ("C11", "2"), ("C12", "2"), ("C13", "2"), ("C14", "2"),
            ("D1", "2"), ("D2", "2"), ("D3", "2"), ("D4", "2"), ("D5", "2"), ("D6", "1"), ("D7", "1"), ("D8", "1"),
            ("R11", "2"), ("TP4", "1"), ("R14", "2"), ("R24", "2"), ("R29", "2"),
            ("U1", "2"), ("U1", "3"), ("U2", "2"), ("U2", "3"), ("U3", "4"), ("U5", "4"), ("U6", "3"), ("Q4", "2"), ("SW1", "2")],
}
netobj = {}
for name, conns in NETS.items():
    n = pcbnew.NETINFO_ITEM(board, name)
    board.Add(n)
    netobj[name] = n
    for ref, padnum in conns:
        hit = [p for p in fps[ref].Pads() if p.GetNumber() == padnum]
        if not hit:
            raise SystemExit(f"no pad {ref}.{padnum}")
        for p in hit:
            p.SetNet(n)

for ref in ("J1", "J2", "J3", "J4", "J5"):
    for p in fps[ref].Pads():
        p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_THERMAL)


def seg(x1, y1, x2, y2):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(V(x1, y1)); s.SetEnd(V(x2, y2))
    s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1))
    board.Add(s)


def arc(sx, sy, mx, my, ex, ey):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_ARC)
    s.SetArcGeometry(V(sx, sy), V(mx, my), V(ex, ey))
    s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1))
    board.Add(s)


k = R * (1 - 0.70710678)
seg(R, 0, W - R, 0); seg(W, R, W, H - R); seg(W - R, H, R, H); seg(0, H - R, 0, R)
arc(W - R, 0, W - k, k, W, R)
arc(W, H - R, W - k, H - k, W - R, H)
arc(R, H, k, H - k, 0, H - R)
arc(0, R, k, k, R, 0)


def zone(netname, layer, pts, prio, clearance=0.6, connect=pcbnew.ZONE_CONNECTION_FULL, spoke=1.0):
    z = pcbnew.ZONE(board)
    z.SetLayer(layer)
    z.SetNet(netobj[netname])
    ol = z.Outline(); ol.NewOutline()
    for x, y in pts:
        ol.Append(mm(x), mm(y))
    z.SetAssignedPriority(prio)
    z.SetLocalClearance(mm(clearance))
    z.SetMinThickness(mm(0.25))
    z.SetPadConnection(connect)
    z.SetThermalReliefGap(mm(0.5))
    z.SetThermalReliefSpokeWidth(mm(spoke))
    board.Add(z)


zone("VIN_A", pcbnew.F_Cu, [(1.5, 11), (16.5, 11), (16.5, 14.2), (12.1, 14.2), (12.1, 22.3), (9.6, 22.3), (9.6, 24.4), (1.5, 24.4)], 2)
# VIN_B is not a mirror of VIN_A: Q2 is turned 180 deg, so its gate pin is at the top and needs a gap there for its via
zone("VIN_B", pcbnew.F_Cu, [(55.5, 11), (70.5, 11), (70.5, 24.4), (62.4, 24.4), (62.4, 22.3), (59.9, 22.3), (59.9, 18.75),
                            (62.0, 18.75), (62.0, 14.2), (55.5, 14.2)], 2)
# VOUT: top pour joining both MOSFET drains; a solid bottom-layer strip carries the output current down to J3/J5
# (signals cross it on the top layer); J3 has its own top island, stitched to the strip with vias (route_prep.py)
zone("VOUT", pcbnew.F_Cu, [(15.6, 16.5), (20, 16.5), (20, 12), (52, 12), (52, 16.5), (56.4, 16.5), (56.4, 24.5), (15.6, 24.5)], 2)
zone("VOUT", pcbnew.B_Cu, [(18.5, 15.5), (29.5, 15.5), (29.5, 57.5), (18.5, 57.5)], 2)
zone("VOUT", pcbnew.F_Cu, [(7, 47.5), (21.5, 47.5), (21.5, 57.0), (7, 57.0)], 2)
# Q3D: heat-spreading copper for the R8/R9 drain resistors (up to about 0.12 W each), on both layers, stitched with vias
zone("Q3D", pcbnew.F_Cu, [(33.3, 25.3), (37.2, 25.3), (37.2, 28.1), (34.4, 28.1), (34.4, 31.0), (32.2, 31.0), (32.2, 29.8),
                          (33.3, 28.7)], 2, clearance=0.4)
# the bottom Q3D pour sits under the VOUT drain pour (about 1.3 cm2), leaving bottom GND free under C7/R11/C10
zone("Q3D", pcbnew.B_Cu, [(30.5, 16.5), (41.0, 16.5), (41.0, 29.0), (30.5, 29.0)], 2, clearance=0.4)
edge = [(0.5, 0.5), (W - 0.5, 0.5), (W - 0.5, H - 0.5), (0.5, H - 0.5)]
# GND: solid connection to SMD pads (reflowed); the connector pads keep thermal reliefs, with 1 mm spokes for current
zone("GND", pcbnew.B_Cu, edge, 0, clearance=0.3, connect=pcbnew.ZONE_CONNECTION_FULL, spoke=1.0)
zone("GND", pcbnew.F_Cu, edge, 0, clearance=0.3, connect=pcbnew.ZONE_CONNECTION_FULL, spoke=1.0)

ka = pcbnew.ZONE(board)
ka.SetIsRuleArea(True)
ka.SetLayerSet(pcbnew.LSET.AllCuMask())
ka.SetDoNotAllowZoneFills(True); ka.SetDoNotAllowVias(True)
ka.SetDoNotAllowTracks(False); ka.SetDoNotAllowPads(False); ka.SetDoNotAllowFootprints(False)
ol = ka.Outline(); ol.NewOutline()
for x, y in [(53.9, 44.8), (66.0, 44.8), (66.0, 58.5), (53.9, 58.5)]:
    ol.Append(mm(x), mm(y))
ka.SetZoneName("J4 isolation (3 mm)")
board.Add(ka)


def silk(txt, x, y, size=1.0, bold=False):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(txt)
    t.SetPosition(V(x, y))
    t.SetLayer(pcbnew.F_SilkS)
    t.SetTextSize(V(size, size))
    t.SetTextThickness(mm(size * (0.2 if bold else 0.15)))
    board.Add(t)


# bottom-side legend: LEDs, alarm contact, licence (back_silk.py). Its line positions are chosen to clear the vias of
# the routed board, so after re-routing, run back_silk.py again to check it.
back_silk.add_back_silk(board)

# logos (silkscreen-only footprints generated by make_logo_footprints.py)
# G3 is the PowerMUX logo on the back, mirrored to read from the back, along the rear edge (2026-12-04)
for gref, gname, gx, gy, back in ((("G1", "PowerMUX_Logo", 36.0, 20.7, False), ("G2", "OSHW_Logo", 23.0, 4.7, False),
                                   ("G3", "PowerMUX_Logo", 33.8, 3.2, True))):
    g = pcbnew.FootprintLoad(os.path.join(HERE, "ucg_parts.pretty"), gname)
    g.SetReference(gref); g.Reference().SetVisible(False); g.Value().SetVisible(False)
    board.Add(g)
    g.SetPosition(V(gx, gy))
    if back:
        g.Flip(g.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
silk("Solid State ATS", 35.4, 3.6, 1.2, bold=True)
silk("rev F  54V 3.9A max", 35.4, 6.0, 0.8)
silk("IN A 54V", 13.5, 15.3)
silk("IN B 54V", 58.5, 15.3)
silk("OUTPUT jack", 26.0, 44.1, 0.8)
silk("PIGTAIL OUT", 12.5, 57.1, 0.8)
silk("ALARM 1=+ CLOSED=OK", 60.3, 49.5, 0.8)
silk("A OK", 33.6, 57.6, 0.8); silk("B OK", 38.4, 57.6, 0.8); silk("OUT", 43.2, 57.6, 0.8); silk("ALM", 48.0, 57.6, 0.8)
silk("TEST", 4.2, 45.4, 0.8)
for tp, (x, y) in {"VOUT": (24.0, 30.4), "RAIL": (55.5, 29.4), "REF": (51.8, 32.9), "GND": (17.4, 43.6)}.items():
    silk(tp, x, y, 0.8)

# ------------------------------------------------------------------ designator placement
def inflate(b, d):
    b = pcbnew.BOX2I(b.GetPosition(), b.GetSize())
    b.Inflate(mm(d))
    return b


obst = []
for f in board.GetFootprints():
    for pad in f.Pads():
        obst.append(inflate(pad.GetBoundingBox(), 0.15))
    for gi in f.GraphicalItems():
        if gi.GetLayer() != pcbnew.F_SilkS or not gi.IsVisible() if hasattr(gi, "IsVisible") else gi.GetLayer() != pcbnew.F_SilkS:
            continue
        if isinstance(gi, pcbnew.PCB_SHAPE) and gi.GetShape() == pcbnew.SHAPE_T_RECT:
            st, en = gi.GetStart(), gi.GetEnd()
            x0, x1 = sorted((st.x, en.x)); y0, y1 = sorted((st.y, en.y))
            for a, b in (((x0, y0), (x1, y0)), ((x0, y1), (x1, y1)), ((x0, y0), (x0, y1)), ((x1, y0), (x1, y1))):
                bb = pcbnew.BOX2I(pcbnew.VECTOR2I(a[0], a[1]), pcbnew.VECTOR2I(b[0] - a[0], b[1] - a[1]))
                bb.Normalize()
                obst.append(inflate(bb, 0.08))
        else:
            obst.append(inflate(gi.GetBoundingBox(), 0.08))
for item in board.GetDrawings():
    if item.GetLayer() == pcbnew.F_SilkS:
        obst.append(inflate(item.GetBoundingBox(), 0.15))
for f in board.GetFootprints():
    if f.GetReference() in ("G1", "G2", "G3"):
        obst.append(inflate(f.GetBoundingBox(False, False), 0.2))

# keep designators off every part body (courtyards), so they stay visible after assembly
for f in board.GetFootprints():
    if f.GetReference() in ("G1", "G2", "G3"):
        continue
    try:
        obst.append(f.GetCourtyard(pcbnew.F_CrtYd).BBox())
    except Exception:
        pass

edge = pcbnew.BOX2I(V(0.5, 0.5), V(W - 1.0, H - 1.0))


def free(b):
    if not (edge.Contains(b.GetOrigin()) and edge.Contains(b.GetEnd())):
        return False
    return not any(b.Intersects(o) for o in obst)


unplaced = []


def tbox(text, x, y, ang, size=0.8, thick=0.15):
    """Tight box for KiCad stroke-font text (actual glyph extent, not the line-spacing box)."""
    w = len(text) * size * 0.78 + thick
    h = size + thick
    if ang == 90:
        w, h = h, w
    return pcbnew.BOX2I(V(x - w / 2, y - h / 2), V(w, h)), w, h


order = sorted((f for f in board.GetFootprints() if f.Reference().IsVisible() and f.GetReference()[0] != "H"),
               key=lambda f: f.GetCourtyard(pcbnew.F_CrtYd).BBox().GetArea())   # small parts first: they have fewer spots
for f in order:
    ref = f.Reference()
    txt = ref.GetText()
    ref.SetTextSize(V(0.8, 0.8)); ref.SetTextThickness(mm(0.15))
    cb = f.GetCourtyard(pcbnew.F_CrtYd).BBox()
    cx, cy = pcbnew.ToMM(cb.GetCenter().x), pcbnew.ToMM(cb.GetCenter().y)
    L, R_, T, B = (pcbnew.ToMM(v) for v in (cb.GetLeft(), cb.GetRight(), cb.GetTop(), cb.GetBottom()))
    placed = False
    for ang in (0, 90):
        _, tw, th = tbox(txt, 0, 0, ang)
        cands = []
        for d in (-0.3, 0.0, 0.3, 0.7, 1.1, 1.6, 2.2):
            cands += [(cx, T - th / 2 - d), (cx, B + th / 2 + d), (L - tw / 2 - d, cy), (R_ + tw / 2 + d, cy)]
            cands += [(L + tw / 2, T - th / 2 - d), (R_ - tw / 2, T - th / 2 - d), (L + tw / 2, B + th / 2 + d), (R_ - tw / 2, B + th / 2 + d)]
        for x, y in cands:
            bb, _, _ = tbox(txt, x, y, ang)
            if free(bb):
                ref.SetTextAngleDegrees(ang)
                ref.SetPosition(V(x, y))
                obst.append(inflate(bb, 0.1))
                placed = True
                break
        if placed:
            break
    if not placed and os.environ.get("DBG_LABELS"):
        _, tw, th = tbox(txt, 0, 0, 0)
        bb, _, _ = tbox(txt, cx, B + th / 2 + 0.3, 0)
        hits = [o for o in obst if bb.Intersects(o)]
        print("DBG", txt, [(round(pcbnew.ToMM(o.GetLeft()), 2), round(pcbnew.ToMM(o.GetTop()), 2), round(pcbnew.ToMM(o.GetRight()), 2), round(pcbnew.ToMM(o.GetBottom()), 2)) for o in hits])
    if not placed:
        unplaced.append(f.GetReference())
        ref.SetTextAngleDegrees(0)
        ref.SetPosition(V(cx, cy))
print("designators not placed cleanly:", unplaced)

pcbnew.ZONE_FILLER(board).Fill(board.Zones())
pcbnew.SaveBoard(OUT, board)
print("saved", OUT, "footprints", len(fps) + len(HOLES))
