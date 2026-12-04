"""Logo update on the routed board (2026-12-04): a larger open-source-hardware logo on the front, and the PowerMUX 54
logo on the back.

- G2 (front): the OSHW logo is replaced by the 8.0 mm version from ucg_parts.pretty (was 6.8 mm), at OSHW_POS.
  8.5 mm would put a routed via's hole (24.0, 9.3) through the "hardware" lettering.
- G3 (back): the PowerMUX 54 logo (34 x 4.8 mm), mirrored so it reads from the back, along the rear edge at
  BACK_LOGO_POS.
- GND stitching vias (no track attached) whose holes come within 0.12 mm of either logo are removed: a hole through
  the silkscreen breaks the artwork. Any other via in the way stops the script. The pours are then refilled.

Safe to re-run. Run with KiCad's Python:  python.exe logo_update.py   then  python.exe back_silk.py  to re-check the legend.
"""
import math
import os
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(HERE, "powermux54.kicad_pcb")
LIB = os.path.join(HERE, "ucg_parts.pretty")
OSHW_POS = (23.0, 4.7)          # front, centre of the 8.0 x 8.4 mm logo
BACK_LOGO_POS = (33.8, 3.2)     # back, centre of the 34 x 4.8 mm logo (board coordinates)
HOLE_CLEAR = 0.12
F = pcbnew.FromMM


def circle(c, r, n=48):
    r /= math.cos(math.pi / n)
    ch = pcbnew.SHAPE_LINE_CHAIN()
    for k in range(n):
        a = 2 * math.pi * k / n
        ch.Append(int(c.x + r * math.cos(a)), int(c.y + r * math.sin(a)))
    ch.SetClosed(True)
    s = pcbnew.SHAPE_POLY_SET()
    s.AddOutline(ch)
    return s


def artwork(fp, layer):
    ps = pcbnew.SHAPE_POLY_SET()
    for it in fp.GraphicalItems():
        if it.GetLayer() == layer:
            it.TransformShapeToPolygon(ps, layer, 0, F(0.005), pcbnew.ERROR_OUTSIDE)
    ps.Simplify()
    return ps


_removed = []     # keep removed footprints referenced: letting Python free them right away upsets KiCad's SWIG layer


def place_logo(board, ref, name, pos, back):
    g = pcbnew.FootprintLoad(LIB, name)
    g.SetReference(ref)
    g.Reference().SetVisible(False)
    g.Value().SetVisible(False)
    for f in list(board.GetFootprints()):
        if f.GetReference() == ref:
            board.Remove(f)
            _removed.append(f)
    board.Add(g)
    g.SetPosition(pcbnew.VECTOR2I(F(pos[0]), F(pos[1])))
    if back:
        g.Flip(g.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    return g


board = pcbnew.LoadBoard(PCB)
g2 = place_logo(board, "G2", "OSHW_Logo", OSHW_POS, back=False)
g3 = place_logo(board, "G3", "PowerMUX_Logo", BACK_LOGO_POS, back=True)
art = [artwork(g2, pcbnew.F_SilkS), artwork(g3, pcbnew.B_SilkS)]

ends = set()
for t in board.GetTracks():
    if t.GetClass() == "PCB_TRACK":
        ends.update({(t.GetStart().x, t.GetStart().y), (t.GetEnd().x, t.GetEnd().y)})
removed = []
for v in [t for t in board.GetTracks() if t.GetClass() == "PCB_VIA"]:
    hole = circle(v.GetPosition(), v.GetDrillValue() / 2 + F(HOLE_CLEAR))
    for a in art:
        h = a.CloneDropTriangulation()
        h.BooleanIntersection(hole)
        if h.OutlineCount():
            p = v.GetPosition()
            if v.GetNetname() != "GND" or (p.x, p.y) in ends:
                raise SystemExit(f"a routed via at ({pcbnew.ToMM(p.x)}, {pcbnew.ToMM(p.y)}) is under a logo: move the logo")
            removed.append((round(pcbnew.ToMM(p.x), 2), round(pcbnew.ToMM(p.y), 2)))
            board.Remove(v)
            break
for f in board.GetFootprints():          # pad holes
    for p in f.Pads():
        if p.GetDrillSizeX() > 0 and f.GetReference() not in ("G2", "G3"):
            k = pcbnew.SHAPE_POLY_SET()
            p.TransformHoleToPolygon(k, F(HOLE_CLEAR), F(0.005), pcbnew.ERROR_OUTSIDE)
            for a in art:
                h = a.CloneDropTriangulation()
                h.BooleanIntersection(k)
                if h.OutlineCount():
                    raise SystemExit(f"{f.GetReference()} pad {p.GetNumber()} hole is under a logo")

pcbnew.ZONE_FILLER(board).Fill(board.Zones())
board.Save(PCB)
print("G2 OSHW logo (front) at", OSHW_POS, "| G3 PowerMUX logo (back) at", BACK_LOGO_POS)
print("stitching vias removed:", removed or "none")
