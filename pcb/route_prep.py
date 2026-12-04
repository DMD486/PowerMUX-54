"""Prepare powermux54.kicad_pcb for autorouting and export a Specctra DSN for Freerouting.

  - net classes: HV (54 V nets: wider tracks, more clearance), GND (wider tracks), default
  - hand-routes (and locks) everything that carries power or needs a particular path:
      gate drives, LM5050 IN/OUT pins, the R8/R9/R10/R19 VOUT stubs (heat into the VOUT pour),
      VOUT stitching vias between the pours, Q3D heat-spreader vias, and the isolated alarm traces
  - temporary "routing keepout" areas stop the autorouter from cutting through the power pours;
    route_import.py removes them again
  - makes the J4 isolation area forbid tracks/vias, so the autorouter keeps everything else out
Run with KiCad's Python:  python.exe route_prep.py out.dsn
"""
import os
import sys
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(HERE, "powermux54.kicad_pcb")
mm = pcbnew.FromMM
toMM = pcbnew.ToMM
V = lambda x, y: pcbnew.VECTOR2I(mm(x), mm(y))

b = pcbnew.LoadBoard(PCB)
ds = b.GetDesignSettings()
ns = ds.m_NetSettings

dflt = ns.GetDefaultNetclass()
dflt.SetClearance(mm(0.2)); dflt.SetTrackWidth(mm(0.25)); dflt.SetViaDiameter(mm(0.6)); dflt.SetViaDrill(mm(0.3))

HV_NETS = ["VIN_A", "VIN_B", "VOUT", "VS1", "VS2", "GATE1", "GATE2", "Q3D", "LEDR1", "LEDR2", "LEDR_K"]
for name, clr, tw, vd, vdr, nets in (("HV", 0.3, 0.4, 0.8, 0.4, HV_NETS), ("GND", 0.2, 0.4, 0.6, 0.3, ["GND"])):
    if ns.HasNetclass(name):          # already set up by a previous run (stored in the .kicad_pro)
        nc = ns.GetNetClassByName(name)
    else:
        nc = pcbnew.NETCLASS(name)
        ns.SetNetclass(name, nc)
        for n in nets:
            ns.SetNetclassPatternAssignment(n, name)
    nc.SetClearance(mm(clr)); nc.SetTrackWidth(mm(tw)); nc.SetViaDiameter(mm(vd)); nc.SetViaDrill(mm(vdr))
ns.RecomputeEffectiveNetclasses()

if len(b.GetTracks()):
    raise SystemExit("board already has tracks: run build_board.py first to get a fresh unrouted board")

fp = {f.GetReference(): f for f in b.GetFootprints()}


def pad(r, n):
    p = next(p for p in fp[r].Pads() if p.GetNumber() == n).GetPosition()
    return toMM(p.x), toMM(p.y)


net = lambda name: b.FindNet(name)


def track(pts, netname, width=0.4, layer=pcbnew.F_Cu):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(b)
        t.SetStart(V(x0, y0)); t.SetEnd(V(x1, y1))
        t.SetWidth(mm(width)); t.SetLayer(layer); t.SetNet(net(netname)); t.SetLocked(True)
        b.Add(t)


def via(x, y, netname, dia=0.8, drill=0.4):
    v = pcbnew.PCB_VIA(b)
    v.SetPosition(V(x, y))
    v.SetWidth(pcbnew.F_Cu, mm(dia)); v.SetDrill(mm(drill))
    v.SetNet(net(netname)); v.SetLocked(True)
    b.Add(v)


def rule_area(name, layer, x0, y0, x1, y1, tracks=True, vias=False):
    z = pcbnew.ZONE(b)
    z.SetIsRuleArea(True)
    ls = pcbnew.LSET()
    ls.AddLayer(layer)
    z.SetLayerSet(ls)
    z.SetDoNotAllowTracks(tracks); z.SetDoNotAllowVias(vias); z.SetDoNotAllowZoneFills(False)
    z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
    ol = z.Outline(); ol.NewOutline()
    for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        ol.Append(mm(x), mm(y))
    z.SetZoneName(name)
    b.Add(z)


# --- channel A: U1 turned 90 deg, GATE pin (5) points straight up at Q1's gate pin (4) ---
g_u, g_q = pad("U1", "5"), pad("Q1", "4")
track([g_u, (g_u[0], g_q[1])], "GATE1")
ia = pad("U1", "4"); qa = pad("Q1", "3")                       # U1 IN -> Q1 source pins / VIN_A pour
track([ia, (ia[0], qa[1]), qa], "VIN_A")
oa = pad("U1", "6")                                            # U1 OUT -> via -> bottom VOUT strip
track([oa, (oa[0] - 0.55, oa[1] + 0.35), (8.8, 25.25)], "VOUT")
via(8.8, 25.25, "VOUT")
track([(8.8, 25.25), (19.3, 25.25)], "VOUT", layer=pcbnew.B_Cu)
r5 = pad("R5", "1")                                            # R5 (OUT LED detector) has no top-side way in: bottom track
track([r5, (r5[0], r5[1] + 1.5)], "VOUT"); via(r5[0], r5[1] + 1.5, "VOUT")
track([(r5[0], r5[1] + 1.5), (r5[0], 25.25 + (8.8 - r5[0])), (8.8, 25.25)], "VOUT", layer=pcbnew.B_Cu)

# --- channel B: U2 turned 180 deg; Q2's gate pin is at the top of the MOSFET, so the gate drive dives to the bottom layer ---
g_u, g_q = pad("U2", "5"), pad("Q2", "4")
gv1 = (g_u[0] - 1.65, g_u[1]); gv2 = (g_q[0], g_q[1] - 1.5)
track([g_u, gv1], "GATE2"); via(*gv1, "GATE2")
track([gv1, (gv2[0] - 0.0, gv1[1] - (gv2[0] - gv1[0])), gv2], "GATE2", layer=pcbnew.B_Cu)
via(*gv2, "GATE2"); track([gv2, g_q], "GATE2")
ib = pad("U2", "4"); qb = pad("Q2", "1")                       # U2 IN -> Q2 source pin 1 / VIN_B pour
track([ib, (ib[0], ib[1] - 0.85), (qb[0], ib[1] - 0.85 - (qb[0] - ib[0])), qb], "VIN_B")
ob = pad("U2", "6")                                            # U2 OUT -> top VOUT pour
track([ob, (ob[0] - 2.16, ob[1]), (ob[0] - 3.16, ob[1] - 1.0), (ob[0] - 3.16, 24.2)], "VOUT")

# --- VOUT stubs: wide, short links from the resistors' VOUT pads into the pour (heat and current) ---
for r, w in (("R8", 1.0), ("R9", 1.0), ("R10", 0.8), ("R19", 1.0)):
    x, y = pad(r, "1")
    track([(x, y), (x, 24.2)], "VOUT", width=w)

# --- VOUT stitching: top drain pour <-> bottom output strip (rows clear of the silkscreen logo) ---
for x, y in ([(x, 16.2) for x in (20.5, 21.8, 26.0, 27.3, 28.6)] +
             [(20.5 + 1.3 * i, 17.4) for i in range(7)] +
             [(20.0 + 1.4 * i, 23.75) for i in range(7)]):
    via(x, y, "VOUT")
# J3 top island <-> bottom output strip
for x in (19.4, 20.6):
    for y in (49.0, 50.5, 52.0, 53.5, 55.0, 56.3):
        via(x, y, "VOUT")
# --- Q3D heat spreader: top pour between R8/R9 <-> bottom pour ---
for x, y in ((35.25, 25.9), (35.25, 27.4), (36.6, 27.85), (33.8, 28.3)):
    via(x, y, "Q3D")

# --- GND pads that sit inside a power pour: short stub straight out to a via into the bottom GND pour ---
for ref, num, dx, dy in (("D1", "2", 0, -1.5), ("D4", "2", 0, -1.5), ("D2", "2", 0, -1.5), ("D5", "2", 0, -1.5),
                         ("C1", "2", 0, -1.4), ("C2", "2", 0, -1.4), ("C3", "2", 0, -1.85), ("C13", "2", 0, -1.85),
                         ("D3", "2", 0, -1.9)):
    x, y = pad(ref, num)
    track([(x, y), (x + dx, y + dy)], "GND")
    via(x + dx, y + dy, "GND", dia=0.6, drill=0.3)

# --- Q3D: direct tracks Q3 drain -> R8 -> R9 under the spreader pour, so the node never depends on the pour ---
q3 = pad("Q3", "3"); r8 = pad("R8", "2"); r9 = pad("R9", "2")
track([q3, (r8[0], q3[1] - (r8[0] - q3[0])), r8], "Q3D", width=0.6)
track([r8, r9], "Q3D", width=0.8)

# --- R6 (U1 VS filter) VOUT end: top track to a via on the R5 bottom track ---
r6 = pad("R6", "1")
track([r6, (5.4, r6[1])], "VOUT"); via(5.4, r6[1], "VOUT")
track([(5.4, r6[1]), (r5[0], r6[1])], "VOUT", layer=pcbnew.B_Cu)

# --- C14 (output decoupling) GND pad -> TP4 (GND test pad), which gets a fan-out via below ---
track([pad("C14", "2"), pad("TP4", "1")], "GND")

# --- fan-out: every SMD GND pad gets a short stub to its own via (or one shared within 1.4 mm) into the bottom GND
#     pour, placed before autorouting so signals are routed around them and no GND pad ends up in a sealed pocket ---
import math
HV = set(HV_NETS)
NO_VIA = [(17.8, 14.8, 30.2, 58.5),      # bottom VOUT strip (+ clearance)
          (29.9, 15.9, 41.6, 29.6),      # bottom Q3D pour
          (15.0, 11.5, 57.0, 25.1),      # top VOUT drain pour
          (1.0, 10.4, 12.7, 25.0),       # top VIN_A pour
          (59.3, 10.4, 71.0, 25.0),      # top VIN_B pour
          (6.4, 46.9, 22.1, 57.6),       # top J3 VOUT island
          (31.6, 24.7, 37.8, 31.6),      # top Q3D pour
          (53.4, 44.3, 66.5, 58.5)]      # J4 isolation area
inside = lambda x, y, r: r[0] <= x <= r[2] and r[1] <= y <= r[3]
gnd_code = net("GND").GetNetCode()
allpads = [q for f in b.GetFootprints() for q in f.Pads()]


def clear(shape, layer, me):
    """me=None: shape must clear every pad (a via); me=pad: a stub from that pad, which may touch GND pads."""
    for q in allpads:
        if not q.IsOnLayer(layer) or (me is not None and q.GetNetCode() == gnd_code):
            continue
        c = 0.35 if q.GetNetname() in HV else 0.25
        if q.GetEffectiveShape(layer).Collide(shape, mm(c)):
            return False
    for t in b.GetTracks():
        if t.GetNetCode() == gnd_code:
            continue
        if t.Type() == pcbnew.PCB_VIA_T or t.GetLayer() == layer:
            if t.GetEffectiveShape(layer).Collide(shape, mm(0.35 if t.GetNetname() in HV else 0.25)):
                return False
    return True


def drills_ok(x, y):
    for t in b.GetTracks():
        if t.Type() == pcbnew.PCB_VIA_T and math.hypot(toMM(t.GetPosition().x) - x, toMM(t.GetPosition().y) - y) < 0.9:
            return False
    for q in allpads:
        if q.HasHole() and math.hypot(toMM(q.GetPosition().x) - x, toMM(q.GetPosition().y) - y) < \
                max(toMM(q.GetDrillSize().x), toMM(q.GetDrillSize().y)) / 2 + 0.8:
            return False
    return True


has_gnd_track = {(round(toMM(t.GetStart().x), 2), round(toMM(t.GetStart().y), 2)) for t in b.GetTracks()
                 if t.GetNetCode() == gnd_code and t.Type() == pcbnew.PCB_TRACE_T}
fan = []          # GND fan-out vias placed here
fails = []
for f in b.GetFootprints():
    for p in f.Pads():
        if p.GetNetCode() != gnd_code or p.HasHole() or not p.IsOnLayer(pcbnew.F_Cu):
            continue
        c = p.GetPosition(); cx, cy = toMM(c.x), toMM(c.y)
        if (round(cx, 2), round(cy, 2)) in has_gnd_track and f.GetReference() not in ("TP4",):
            continue            # already stubbed above
        if any(inside(cx, cy, NO_VIA[-1]) for _ in [0]):
            continue
        fc = f.GetPosition(); ox, oy = cx - toMM(fc.x), cy - toMM(fc.y)   # outward direction from the part centre
        on = math.hypot(ox, oy) or 1.0
        done = False
        for vx, vy in fan:      # share a nearby fan-out via
            if math.hypot(vx - cx, vy - cy) <= 1.4 and clear(pcbnew.SHAPE_SEGMENT(c, V(vx, vy), mm(0.4)), pcbnew.F_Cu, p):
                track([(cx, cy), (vx, vy)], "GND"); done = True
                break
        if done:
            continue
        spots = []
        for k in range(36):
            a = k * math.pi / 18
            for rad in [0.9 + 0.1 * i for i in range(22)]:
                x, y = round(cx + rad * math.cos(a), 3), round(cy + rad * math.sin(a), 3)
                score = rad - 0.4 * (math.cos(a) * ox + math.sin(a) * oy) / on
                spots.append((score, x, y))
        for _, x, y in sorted(spots):
            if not (1.0 <= x <= 71.0 and 1.0 <= y <= 57.5) or any(inside(x, y, r) for r in NO_VIA):
                continue
            vs = pcbnew.SHAPE_CIRCLE(V(x, y), mm(0.3))
            if not drills_ok(x, y) or not clear(vs, pcbnew.F_Cu, None) or not clear(vs, pcbnew.B_Cu, None):
                continue
            if not clear(pcbnew.SHAPE_SEGMENT(c, V(x, y), mm(0.4)), pcbnew.F_Cu, p):
                continue
            track([(cx, cy), (x, y)], "GND"); via(x, y, "GND", dia=0.6, drill=0.3); fan.append((x, y)); done = True
            break
        if not done:
            fails.append(f"{f.GetReference()}.{p.GetNumber()}")
print("GND fan-out vias:", len(fan), "| pads without a fan-out:", fails)

# --- isolated alarm traces (U4 output -> J4) ---
c0, c1 = pad("U4", "4"), pad("J4", "1")   # collector
e0, e1 = pad("U4", "3"), pad("J4", "2")   # emitter
track([c0, (c0[0], c1[1] - 2.4), (c1[0], c1[1] - 2.0), c1], "ALM_C", width=0.5)
track([e0, (e0[0], e0[1] + 3.0), (e1[0], e0[1] + 3.0 + (e0[0] - e1[0])), e1], "ALM_E", width=0.5)

# --- temporary keepouts for the autorouter (removed by route_import.py) ---
rule_area("routing keepout: VOUT strip", pcbnew.B_Cu, 19.5, 16.5, 28.5, 56.8)
rule_area("routing keepout: Q3D spreader", pcbnew.B_Cu, 31.0, 17.0, 40.5, 28.5)
rule_area("routing keepout: drain pour", pcbnew.F_Cu, 16.0, 16.9, 56.0, 23.6)
rule_area("routing keepout: J3 island", pcbnew.F_Cu, 7.5, 48.0, 21.0, 56.5)
rule_area("routing keepout: VIN_A pour", pcbnew.F_Cu, 2.5, 12.0, 9.0, 23.4)
rule_area("routing keepout: VIN_B pour", pcbnew.F_Cu, 63.0, 12.0, 69.5, 23.4)
rule_area("routing keepout: Q3D top", pcbnew.F_Cu, 33.3, 25.3, 37.2, 28.0)
for z in b.Zones():
    if z.GetIsRuleArea() and "isolation" in z.GetZoneName():
        z.SetDoNotAllowTracks(True)
        z.SetDoNotAllowVias(True)

pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(PCB, b)
ok = pcbnew.ExportSpecctraDSN(b, sys.argv[1])
print("saved + exported DSN:", ok)
for r in ("U1", "U2", "Q1", "Q2"):
    print(r, {p.GetNumber(): (round(toMM(p.GetPosition().x), 2), round(toMM(p.GetPosition().y), 2)) for p in fp[r].Pads() if p.GetNumber()})
